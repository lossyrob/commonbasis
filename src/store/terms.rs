//! Lexical coverage of one record. A hit names words that occurred somewhere
//! in its fields, without requiring a phrase or inferring a relationship.

use std::collections::HashMap;

pub(super) struct Terms {
    // Positions preserve first occurrence in the query, independent of field order.
    positions: HashMap<String, usize>,
    longest: usize,
}

pub(super) fn words(text: &str) -> impl Iterator<Item = &str> {
    text.split(|c: char| !c.is_alphanumeric())
        .filter(|word| !word.is_empty())
}

// Keep short identifiers and numbers. Skip common English question framing
// so that asking "what do we know about ...?" doesn't match on "we" alone.
const FILLER: &[&str] = &[
    "a", "about", "an", "and", "are", "be", "can", "could", "did", "do", "does", "for", "from",
    "had", "has", "have", "how", "i", "in", "is", "it", "know", "of", "on", "or", "our", "should",
    "that", "the", "this", "to", "was", "we", "were", "what", "when", "where", "which", "who",
    "why", "will", "with", "would", "you",
];

impl Terms {
    pub(super) fn new(query: &str) -> Self {
        let mut positions = HashMap::new();
        for word in words(query).map(str::to_lowercase) {
            if !FILLER.contains(&word.as_str()) {
                let position = positions.len();
                positions.entry(word).or_insert(position);
            }
        }
        let longest = positions.keys().map(String::len).max().unwrap_or(0);
        Self { positions, longest }
    }

    pub(super) fn len(&self) -> usize {
        self.positions.len()
    }

    pub(super) fn matches(&self, fields: impl IntoIterator<Item = impl AsRef<str>>) -> Vec<String> {
        if self.len() == 0 {
            return Vec::new();
        }
        let mut hits = vec![None; self.len()];
        let mut remaining = self.len();
        'fields: for field in fields {
            for word in words(field.as_ref()) {
                // A UTF-8 character uses at most four bytes and lowercases to at
                // least one. Avoid copying oversized tokens (e.g. opaque IDs).
                if word.len() > self.longest * 4 {
                    continue;
                }
                let lowercase;
                let key = if word
                    .bytes()
                    .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit())
                {
                    word
                } else {
                    lowercase = word.to_lowercase();
                    &lowercase
                };
                if let Some((term, &position)) = self.positions.get_key_value(key)
                    && hits[position].is_none()
                {
                    hits[position] = Some(term);
                    remaining -= 1;
                    if remaining == 0 {
                        break 'fields;
                    }
                }
            }
        }
        hits.into_iter().flatten().cloned().collect()
    }
}

#[cfg(test)]
mod tests {
    use super::Terms;

    #[test]
    fn distinct_coverage_in_query_order() {
        let terms = Terms::new("What do we know about DATABASE performance? Database!");
        assert_eq!(terms.len(), 2);
        assert!(terms.matches(["We know about databases."]).is_empty());
        assert_eq!(
            terms.matches(["performance performance", "PERFORMANCE"]),
            ["performance"]
        );
        assert_eq!(
            terms.matches(["Performance", "Database"]),
            ["database", "performance"]
        );
    }

    #[test]
    fn path_and_identifier_components_are_whole_words() {
        let terms = Terms::new("café/IO-test_v2.rs #42");
        assert_eq!(terms.len(), 6);
        assert_eq!(
            terms.matches([r"dir\CAFÉ\test_io-v2.RS", "issue 42"]),
            ["café", "io", "test", "v2", "rs", "42"]
        );
        assert!(terms.matches(["radio tests v20 142"]).is_empty());
    }

    #[test]
    fn no_searchable_words() {
        for query in ["", "---?!", "What do we know?"] {
            let terms = Terms::new(query);
            assert_eq!(terms.len(), 0);
            assert!(terms.matches(["What do we know?"]).is_empty());
        }
    }

    #[test]
    fn long_token_does_not_hide_later_matches() {
        let terms = Terms::new("key missing");
        assert_eq!(
            terms.matches([format!("{} KEY", "KEY".repeat(100_000))]),
            ["key"]
        );
    }
}
