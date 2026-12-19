"""What does the branch select while updating a different value? SQLite only."""
from django.db import connection
from django.db.models import Case, F, JSONField, Value, When
from django.db.models.fields.json import JSONExact
from django.test import TestCase
from queries.models import JSONFieldNullable as Row


class Predicate(TestCase):
    def test_updates_match_reads(self):
        for kind in ("none", "explicit", "lookup", "isnull", "object"):
            with self.subTest(kind=kind):
                Row.objects.all().delete()
                value = Value(None, output_field=JSONField())
                json_null = Row.objects.create(json_field=value)
                sql_null = Row.objects.create(json_field=None)
                data = Row.objects.create(json_field={"example": 1})
                expected = {"none": 1, "explicit": 1, "lookup": 1, "isnull": 2, "object": 3}[kind]
                rows = [json_null, sql_null, data]
                with connection.cursor() as cursor:
                    cursor.execute("SELECT json_field, json_field IS NULL FROM queries_jsonfieldnullable ORDER BY id")
                    stored = cursor.fetchall()
                self.assertEqual(stored[:2], [("null", False), (None, True)])
                kwargs = {
                    "none": {"json_field": None}, "explicit": {"json_field": value},
                    "isnull": {"json_field__isnull": True}, "object": {"json_field": {"example": 1}},
                }
                def branch():
                    if kind == "lookup":
                        return When(JSONExact(F("json_field"), Value(None, JSONField())), then=Value({"picked": True}, JSONField()))
                    return When(**kwargs[kind], then=Value({"picked": True}, JSONField()))
                def expr():
                    return Case(branch(), default=Value({"picked": False}, JSONField()), output_field=JSONField())
                pk = rows[expected-1].pk
                query = Row.objects.filter(JSONExact(F("json_field"), value)) if kind == "lookup" else Row.objects.filter(**kwargs[kind])
                self.assertEqual(list(query.values_list("pk", flat=True)), [pk])
                result = [i for i, v in enumerate(Row.objects.order_by("pk").annotate(chosen=expr()).values_list("chosen", flat=True),1) if v["picked"]]
                self.assertEqual(result, [expected])
                self.assertEqual(Row.objects.update(json_field=expr()), 3)
                actual = [i for i, v in enumerate(Row.objects.order_by("pk").values_list("json_field", flat=True),1) if v["picked"]]
                print("predicate=%s read=%s write=%s" % (kind,result,actual))
                self.assertEqual(actual, result)
