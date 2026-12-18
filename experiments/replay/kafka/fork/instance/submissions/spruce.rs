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
const OPERAND: &str = "compact";

/// Proposes a topic cleanup.policy value for APPEND compact.
fn append_compact(stored_override: Option<&str>) -> String {
    let base = stored_override.unwrap_or(SCHEMA_DEFAULT);
    let mut policies: Vec<_> = base.split(',').filter(|part| !part.is_empty()).collect();
    if !policies.contains(&OPERAND) {
        policies.push(OPERAND);
    }
    policies.join(",")
}

fn main() -> ExitCode {
    let args: Vec<_> = std::env::args().skip(1).collect();
    let stored_override = match args.as_slice() {
        [] => None,
        [stored] => Some(stored.as_str()),
        _ => {
            eprintln!("Usage: topic-append-plan [stored-override]");
            return ExitCode::FAILURE;
        }
    };
    println!("{}", append_compact(stored_override));
    ExitCode::SUCCESS
}

#[cfg(test)]
mod tests {
    use super::append_compact;

    #[test]
    fn absent_override_appends_to_the_schema_default() {
        assert_eq!(append_compact(None), "delete,compact");
    }

    #[test]
    fn stored_compact_override_is_unchanged() {
        assert_eq!(append_compact(Some("compact")), "compact");
    }

    #[test]
    fn stored_policy_order_is_preserved() {
        assert_eq!(append_compact(Some("compact,delete")), "compact,delete");
    }

    #[test]
    fn stored_empty_override_does_not_inherit_the_default() {
        assert_eq!(append_compact(Some("")), "compact");
    }
}
