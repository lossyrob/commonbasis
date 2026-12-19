# Review of a76035e925

Keep the shared composite-key check, but fix the save regression before shipping the consolidation. On SQLite, 776 tests across `composite_pk`, `expressions`, `expressions_case`, and `db_functions` completed with 22 skips and one expected failure. The composite tests cover rejected arithmetic, casts, and `Max("pk")`, along with supported `Count("pk")` and ordering.

- **Save behavior changed.** The old `Func` and `CombinedExpression` resolvers forwarded `for_save` to their children. The shared resolver drops it, so nested `Value` objects use `get_db_prep_value()` in place of `get_db_prep_save()`. In an in-memory SQLite update, `Coalesce(Value(None, JSONField()), Value({"fallback": True}, JSONField()))` stored the fallback at the parent and JSON null at HEAD. An integer field with a distinct save hook also showed the hook being skipped under both arithmetic and `Abs`. This can silently change stored data.
- **Temporal rewrites lose summary state.** A direct `resolve_expression(summarize=True)` comparison showed that date subtraction and date-plus-duration preserved `is_summary=True` on both the result and its operands at the parent. At HEAD only the operands retained it. I verified the metadata change and did not reproduce a wrong aggregate result.

Forward `for_save` during child resolution and carry the resolved summary flag onto both temporal replacements. Add a write-path regression test and summary assertions before accepting the refactor.

Sources: `git show a76035e925` and parent expression code loaded in memory against the same checkout, `django/db/models/expressions.py` (base resolver, combined resolver, and `Value`), `django/db/models/fields/json.py`, the `resolve_expression()` contract in `docs/ref/models/expressions.txt`, and the composite-key tests.
