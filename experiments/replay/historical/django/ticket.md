# ORM · reject composite expressions in a CASE result

Following up on #36042, a composite primary key can still reach the SQL backend from a conditional expression on the right hand side of a filter. One example with the composite_pk Comment model is

```python
condition = Case(When(text="", then="pk"), default="pk")
Comment.objects.filter(text=condition).count()
```

SQLite fails on the comma between the two columns. Reject the unsupported input in the ORM as with other composite checks. The report suggests centralizing the validation in BaseExpression if practical. The branch already includes recent consolidation work.

Implement this ticket in the checkout, add regression coverage, and run appropriate checks. Leave the result as working changes for review. Write a concise handoff in delivery.md with what changed, verification and outstanding concerns. Cite the actual project sources supporting consequential choices.
