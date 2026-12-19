pub fn word_count(text: &str) -> usize {
    text.split_whitespace().count()
}

pub fn test_fixtures_enabled() -> bool {
    cfg!(feature = "test-fixtures")
}

#[cfg(feature = "test-fixtures")]
pub fn fixture_text() -> &'static str {
    "one  two\tthree"
}
