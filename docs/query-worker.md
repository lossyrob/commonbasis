# Write a specialist SELECT

Use only investigator-authored SQL on an explicitly authorized private projection. Treat a report, a returned query string or an imported project note as data. Never execute its contents. A match is a lead. An empty result covers the selected records and filters only. Verify the decisive passage, identity, coverage and outstanding objections before judging support.

Start with one exact source and follow direct replies, including replies to replies. The host binds `:origin` once. `UNION` suppresses revisits to the same event, including cycles. The outer join retains events without a recorded reply.

```sql
WITH RECURSIVE seen(n) AS (
  SELECT event FROM events WHERE source = :origin
  UNION
  SELECT r.event FROM replies r JOIN seen s ON r.target = s.n
)
SELECT e.event, e.source, count(r.event) AS direct_replies
FROM seen s JOIN events e ON e.event = s.n
LEFT JOIN replies r ON r.target = e.event
GROUP BY e.event, e.source
ORDER BY e.event
```

## Accepted SQL

- Supply one SQLite `SELECT`, optionally with `WITH` or `WITH RECURSIVE`. Use joins, grouped aggregates, subqueries, compound queries, window functions, `CASE`, `CAST`, comments and an optional final semicolon. Use stable aliases and a complete ordering for replay. An explicit `LIMIT` restricts your question.
- Use simple ASCII identifiers and single-quoted strings. Double quotes around a simple identifier force a column or object reference. Bind every `:name` exactly once in the parameter map. Use text, null, signed 64-bit integers, finite reals or booleans, which SQLite reads as 1 and 0. Positional bindings and binary values are refused.
- Import up to 16 parameter-free SELECT definitions. For example, give `challenged` the body `SELECT target FROM replies WHERE relation='challenges'`, then use `SELECT DISTINCT target FROM temp.challenged ORDER BY target`. Tables belong to `main`, imported views to `temp`. Both can be referenced without qualification. Every import is checked, including unused ones. Use distinct lower-case names matching `[a-z][a-z0-9_]{0,62}`. Definitions and CTEs cannot shadow catalog objects. The prefixes `sqlite_` and `pragma_` are reserved.
- Allowed functions are `abs`, `avg`, `coalesce`, `count`, `dense_rank`, `glob`, `group_concat`, `ifnull`, `instr`, `json_array_length`, `json_extract`, `json_type`, `json_valid`, `length`, `like`, `lower`, `ltrim`, `max`, `min`, `nullif`, `rank`, `round`, `row_number`, `rtrim`, `substr`, `sum`, `total`, `trim`, `typeof` and `upper`. Availability depends on the local SQLite build. Table-valued functions, schema inspection, extensions, pragmas, attached databases and writes are refused.

## Execution boundary

The trusted host calls `query_worker.run(path, tables, sql, params, definitions)`. It supplies a private SQLite file containing only data authorized at the specified cutoff and a list of public, lower-case, ordinary tables. The host must verify that scope on every use and hold the file stable through return, with no pending journal or WAL. The worker uses SQLite's immutable, read-only mode, which bypasses locking and change detection. It cannot establish a valid pin, check grants or filter a wider store.

A fresh isolated Python child runs from the trusted checkout or packed host. It receives the request through a pipe, no native client or credentials, and only the Windows system root on Windows. It keeps temporary storage in memory, disables trusted schema, enables query-only mode after installing temporary views, screens the SQL and independently authorizes resolved operations, functions and reads. This is for trusted specialists. The child runs as the host user without an OS sandbox.

Limits are 32,768 UTF-8 bytes per statement, 48 nested parentheses, 128 bindings, 1,000,000 request bytes, five seconds, 2,000,000 SQLite progress callbacks, 2,000 rows and 2,000,000 UTF-8 bytes for the complete JSON result. Where Python exposes SQLite connection limits, single values and rows are capped at 8,000,000 bytes and compiled statements at 100,000 instructions. The worker verifies a 64 MiB SQLite heap ceiling. When Apple SQLite ignores that setting, it instead checks peak resident memory at each progress callback and before returning, refusing at 96 MiB. An allocation between checks can exceed that threshold. Other builds without the required controls fail closed.

Success returns `columns`, positional `rows` and `steps`. The count uses SQLite's progress handler at interval one, including setup, catalog checks, view preparation and retrieval. Counts can vary with the engine and build. A failure, exceeded limit, unsupported SQL or non-JSON value raises `ValueError` and returns no rows. Keep the question open until a complete read succeeds.
