# Revisit an investigation

Before using a timing to justify a change, ask what actually ran. For one known check, start with its source or the native [CLI](cli.md). For a question across histories, try a local SELECT. An investigator decides which runs count and can challenge the definition.

For a small claim, [compare the tests that support it](coverage.md) by hand. The same run can cover two conditions separately while leaving their combination unverified. To [compare small, versioned inventories](comparison.md) without project access, use the separate offline comparison reader.

`investigate.py` is a separate development entry point. It uses Python 3.9+ with SQLite and an absolute, verified [client](development.md) with schema 4, format 1 and the P11 commands. There is no daemon, direct SQL on the project store, change to normal reads or required migration. Use only where reading **the entire project prefix** is authorized. Native reads can cost considerably more than a focused query.

## Try the question on disposable data

From the repository root set `EXE` to the verified executable and `NEW` to an unused absolute directory. Run this in a fresh shell.

```sh
python3 -B tests/investigation.py --client "$EXE" --home "$NEW"
export SIMPLEX_HOME="$NEW"
```

Copy the printed project, destination and full pin for `overlap` into `PROJECT`, `DEST` and `PIN`. Use the verified local build digest for `BUILD`. In PowerShell set `$env:SIMPLEX_HOME = $NEW` and use `python`. Keep saved JSON in UTF-8.

```sh
python3 -B investigate.py --client "$EXE" --expect-build "$BUILD" \
  --backend local --project "$PROJECT" --expect-destination "$DEST" --at "$PIN" \
  --define runs=tools/investigation/runs.sql \
  --define comparable=tools/investigation/broad.sql \
  --sql tools/investigation/answer.sql --param use=--proposal
```

Repeat at `reduced`, then replace `broad.sql` with `exact.sql` at both pins. Add `--retrospective` when applying a later interpretation to an earlier view. This flag records your assertion. The software cannot know when you first learned a rule. Change the use to `use=--work`. These [definitions](../tools/investigation/) deliberately recognize the fixture's specific reports. They make a narrow assumption about whole, direct withdrawals. They cannot interpret a real invocation, correction or competing report for you.

| Evidence | Broad assumption about named lookup | Require the measured invocation |
| --- | --- | --- |
| Before the withdrawal | Runs 4 and 6 transfer | Neither measured named lookup. Both measured refresh. |
| After the withdrawal | Only 4 transfers | Named lookup still lacks support. Refresh retains 4 and loses 6. |

A claim can keep the same answer while losing independent support. An unsupported use and an explicit objection are different. In this example event 12 withdraws the suggestion at 5. Inspect the original assessment at 4 separately.

## Ask a different question

Omit the SQL, parameters and definitions for a catalog. Supply a UTF-8 SELECT file, with optional text parameters like `--param path=jobs/scan.py`. A view definition is another SELECT. List every import explicitly under a distinct lower-case name. Use stable ordering for replay. For example, follow suggestions and direct replies to a report, including later replies to replies.

```sql
WITH RECURSIVE
edges(event, target) AS (
  SELECT event, target FROM suggestions UNION ALL SELECT event, target FROM replies
),
seen(event) AS (
  SELECT event FROM events WHERE source=:path
  UNION SELECT edges.event FROM edges JOIN seen ON edges.target=seen.event
)
SELECT e.event, e.actor, e.source, e.body, r.relation, r.target, r.part
FROM seen JOIN events e USING(event) LEFT JOIN replies r USING(event)
ORDER BY e.event
```

Two SQLite details matter when checking for missing evidence.

- Parameters are text. Numeric key columns such as `events.event` convert them for comparison, but expressions can lose that behavior. For a verified integer argument, use `json_extract(raw,'$.revision') = CAST(:rev AS INTEGER)` or `kind='publication' AND basis = CAST(:base AS INTEGER)`. Receipt bases are pin strings. Comparing text directly with a JSON number or a publication base can silently miss a row. Validate the argument first because SQLite can convert invalid text to zero.
- Name a column when counting or testing a recursive result. For the example above, replace the final SELECT with `SELECT count(event) FROM seen`. The reader can refuse `count(*)` or `EXISTS (SELECT 1 FROM seen)` as unauthorized. A refusal leaves the question open.

### Inspect the evidence

- `events.raw` contains the native change or original receipt as JSON. `reviews`, `citations`, `links` and `inputs` preserve each publication, its sources and selected inputs. Join `inputs.target` to the original event. Check `part` on both input and reply. A challenge to an unselected passage can leave the selected passage alone. Check applicability with native `trace` at the same pin.
- `reports` retains coverage, evaluations and open challenges as returned by the native reader. `suggestions` uses the scanner's v1 locator decoder. An edge records a proposal. Check its replies and original source.
- `entries`, `checks` and `dependencies` are one v1 interpretation. Read `details` for the complete action and `events` for its origin. `routes` records which proposal selectors returned each entry. Count distinct events for evidence. Inspect `invalid_workstream` before relying on absence. The reader asks for each detected proposal independently, even when connected selectors return the same entries.
- A pin bounds logical history. Adjacent revisions can belong to one atomic publication. A replayable prefix alone cannot show what a reader could have seen, actually saw or relied on. Check separate observation evidence for that.

A client warning, wrong pin, incomplete page sequence, inconsistent response, missing import or query failure stops the run. An empty result covers only the completed inputs under your filter. Native summaries still depend on the trusted client. Use this tool on modest histories with trusted local SQL only. It holds the prefix in memory, limits statements, functions and execution, and refuses partial answers above 2,000 rows or 2 MB of encoded row data. These are mistake guards. SQLite can still consume substantial resources.

## Bound external evidence

Use `--sources FILE` for an investigator's dated inventory. Set expected locations and versions independently of what you managed to fetch. Use UTC seconds. An earlier effective date cannot move a later arrival into the window.

```json
{
  "through": "2026-12-20T01:00:00Z",
  "expected": {"run": ["log", "v2"]},
  "sources": [
    {"id":"run", "locator":"log", "revision":"v2", "available":"2026-12-20T00:00:00Z",
     "effective":"2026-12-18", "body":"Measured refresh only."}
  ]
}
```

The reader checks membership, versions and availability against this inventory. You verify authenticity, omissions and effective time. If a source is missing, report the gap. To investigate a smaller scope separately, declare the reduced inventory and explain the exclusion. No supplied inventory means external evidence was outside the read.

## Hand off and reverse

Keep the question and decision deadline, exact trusted checkout, verified executable, recipe and result, ordered SQL, imports, arguments, authorized sources and gaps together under existing access rules. Record alternatives, what you checked and the next trigger. Put your verdict separately. Someone with only the older CLI can follow the source, pin and event numbers.

- Compare the client build, SQLite version and model. The model digest covers the adapter, checkout scanner, query and named definitions. It excludes parameters, engine and project data. For a known combination require `--expect-model DIGEST` and `--expect-build DIGEST` from an independent verified run. Changing an import intentionally creates a different model. Never take expected values from an unverified offer.
- Use `--replay saved.json` with the same inputs. It compares recipe 1 including destination, evidence, summaries, external inventory, adapter, SQLite version, SQL, definitions, parameters and ordered result. It ignores page size, call timing, native binary identity and operation ID. A different engine or destination may warrant a separate comparison. The digests cannot reconstruct missing files.
- Native activity is off by default. Only with disposable data, `--capture` permits normal client activity under the printed operation ID. Verify actual attempts with `activity --operation-filter ID`. SQL and local results stay outside that history.
- To stop, return to the pinned previous executable, checkout, guide and definitions in a new process. Check the original read. Keep a failed combination out of future offers even after a restart, an intervening candidate or a new merge with identical inputs. Recheck affected decisions. Selection and exclusions belong to the receiving maintainer. No automatic selector runs here.
