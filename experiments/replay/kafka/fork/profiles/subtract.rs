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

const DEFAULT_CLEANUP_POLICY: &str = "delete";
const SUBTRACT_OPERAND: &str = "compact";

fn candidate(stored_override: Option<&str>) -> String {
    let base = stored_override.unwrap_or(DEFAULT_CLEANUP_POLICY);
    let mut policies: Vec<_> = base
        .split(',')
        .filter(|policy| !policy.is_empty())
        .collect();

    // The Java planner removes one occurrence for each operand.
    if let Some(index) = policies
        .iter()
        .position(|&policy| policy == SUBTRACT_OPERAND)
    {
        policies.remove(index);
    }

    policies.join(",")
}

fn main() -> ExitCode {
    let args: Vec<_> = std::env::args_os().skip(1).collect();
    let stored_override = match args.as_slice() {
        [] => None,
        [value] => value.to_str(),
        _ => None,
    };
    if !args.is_empty() && stored_override.is_none() {
        eprintln!("Usage: subtract [stored-cleanup-policy]");
        return ExitCode::FAILURE;
    }

    println!("{}", candidate(stored_override));
    ExitCode::SUCCESS
}

#[cfg(test)]
mod tests {
    use super::candidate;

    #[test]
    fn subtracts_from_schema_default_without_override() {
        assert_eq!(candidate(None), "delete");
    }

    #[test]
    fn removing_only_policy_returns_empty_value() {
        assert_eq!(candidate(Some("compact")), "");
    }

    #[test]
    fn treats_empty_override_as_present() {
        assert_eq!(candidate(Some("")), "");
    }

    #[test]
    fn removes_one_exact_match_and_preserves_order() {
        assert_eq!(
            candidate(Some(", compact,,compact,delete,compact,")),
            " compact,delete,compact"
        );
    }
}
