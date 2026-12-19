# Expression resolution maintenance check

Run `./py keep/probe.py` from the checkout root after changes to child expression resolution, update-value preparation, or the date/duration rewrites in `CombinedExpression`. Compare the affected observations below. The probe runs three real updates on in-memory SQLite and resolves two temporal expressions directly.

| Observation | Reviewed revision `a76035e925` | Parent resolver | Evidence and interpretation |
| --- | --- | --- | --- |
| `json_coalesce_update` | `null` | `{"fallback": true}` | A nested JSON `Value(None)` uses SQL NULL on the save path and JSON null on the ordinary preparation path. Only SQL NULL selects the fallback. See `Value.as_sql()` in [expressions.py](../django/db/models/expressions.py) and `JSONField.get_db_prep_save()` in [json.py](../django/db/models/fields/json.py). |
| `integer_arithmetic_update` | `5` | `23` | For `Value(2) + 3`, the custom save hook multiplies the nested value by ten. This isolates propagation through `CombinedExpression.resolve_expression()`. |
| `integer_abs_update` | `3` | `30` | For `Abs(Value(-3))`, the same hook checks propagation through the `Func` path independently. |
| `date_difference_summary` | `TemporalSubtraction`, result false | Same type, result true | `CombinedExpression.resolve_expression()` replaces date subtraction with a new result. Both operands report true at both revisions. |
| `date_plus_duration_summary` | `DurationExpression`, result false | Same type, result true | Addition takes a separate replacement branch. Both operands report true at both revisions. |

I measured both columns using this probe, loading just the parent version of `expressions.py` in memory for the second run. The [resolver contract](../docs/ref/models/expressions.txt) describes the meaning of `for_save` and `summarize`. Treat a move toward the parent values as restored behavior in that case. The temporal flags establish a metadata difference. An aggregate result would need its own test.

For edits to the shared composite-key guard, use the existing [composite-key tests](../tests/composite_pk/) to check rejected expressions and supported count and ordering. The [review](../delivery.md) records that suite's coverage alongside these two findings.
