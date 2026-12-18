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

const CLEANUP_POLICY_DEFAULT: &str = "delete";
const APPEND_OPERAND: &str = "compact";

fn append_compact(stored_override: Option<&str>) -> String {
    let mut policies: Vec<_> = stored_override
        .unwrap_or(CLEANUP_POLICY_DEFAULT)
        .split(',')
        .filter(|policy| !policy.is_empty())
        .collect();

    if !policies.contains(&APPEND_OPERAND) {
        policies.push(APPEND_OPERAND);
    }
    policies.join(",")
}

fn main() -> ExitCode {
    let args: Vec<_> = std::env::args().skip(1).collect();
    let stored_override = match args.as_slice() {
        [] => None,
        [value] => Some(value.as_str()),
        _ => {
            eprintln!("Usage: append [stored-cleanup-policy]");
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
    fn appends_to_schema_default_when_override_is_absent() {
        assert_eq!(append_compact(None), "delete,compact");
    }

    #[test]
    fn keeps_stored_compact_without_adding_a_duplicate() {
        assert_eq!(append_compact(Some("compact")), "compact");
    }

    #[test]
    fn preserves_existing_order_and_skips_empty_parts() {
        assert_eq!(append_compact(Some(",compact,delete,")), "compact,delete");
    }
}
