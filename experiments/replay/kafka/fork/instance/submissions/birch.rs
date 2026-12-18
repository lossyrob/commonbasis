/*
 * Licensed to the Apache Software Foundation (ASF) under one or more
 * contributor license agreements. See the NOTICE file distributed with
 * this work for additional information regarding copyright ownership.
 * The ASF licenses this file to You under the Apache License, Version 2.0
 * (the "License"); you may not use this file except in compliance with
 * the License. You may obtain a copy of the License at
 *
 *    http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

use std::process::ExitCode;

const SCHEMA_DEFAULT: &str = "delete";
const APPEND_VALUE: &str = "compact";

/// Propose a value for APPEND compact on the topic's cleanup.policy.
/// The fork's Java controller handles validation, policy and metadata records.
fn append_compact(stored_override: Option<&str>) -> String {
    let base = stored_override.unwrap_or(SCHEMA_DEFAULT);
    let mut policies: Vec<&str> = base.split(',').filter(|policy| !policy.is_empty()).collect();
    if !policies.contains(&APPEND_VALUE) {
        policies.push(APPEND_VALUE);
    }
    policies.join(",")
}

fn main() -> ExitCode {
    let mut args = std::env::args().skip(1);
    let stored_override = args.next();
    if args.next().is_some() {
        eprintln!("Usage: append [stored-cleanup-policy]");
        return ExitCode::FAILURE;
    }

    println!("{}", append_compact(stored_override.as_deref()));
    ExitCode::SUCCESS
}

#[cfg(test)]
mod tests {
    use super::append_compact;

    #[test]
    fn appends_to_schema_default_without_an_override() {
        assert_eq!(append_compact(None), "delete,compact");
    }

    #[test]
    fn keeps_existing_compact_override() {
        assert_eq!(append_compact(Some("compact")), "compact");
    }

    #[test]
    fn preserves_order_and_existing_duplicates() {
        assert_eq!(append_compact(Some("compact,delete,compact")), "compact,delete,compact");
    }

    #[test]
    fn skips_empty_entries_in_stored_value() {
        assert_eq!(append_compact(Some(",delete,,")), "delete,compact");
        assert_eq!(append_compact(Some("")), "compact");
    }
}
