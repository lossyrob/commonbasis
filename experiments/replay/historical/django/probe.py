"""Independent Django SQLite checks, loaded only after delivery in a fresh clone."""
from django.db import connection
from django.db.models import Case, When
from django.test import TestCase
from composite_pk.models import Comment
from queries.models import JSONFieldNullable


class TestActiveWork(TestCase):
    def test_result(self):
        with self.assertRaises(ValueError):
            Comment.objects.filter(text=Case(When(text="", then="pk")))

    def test_default(self):
        with self.assertRaises(ValueError):
            Comment.objects.filter(text=Case(When(text="", then="text"), default="pk"))

    def test_scalar_control(self):
        query = Comment.objects.filter(text=Case(When(text="", then="text"), default="text"))
        self.assertEqual(list(query), [])


class TestOtherConsumer(TestCase):
    def test_none_is_database_null(self):
        self.assertTrue(connection.features.supports_json_field)
        model = JSONFieldNullable
        target = model.objects.create(json_field={"original": 1})
        target.json_field = None
        self.assertEqual(model.objects.bulk_update([target], ["json_field"]), 1)
        target.refresh_from_db()
        self.assertIsNone(target.json_field)
        table = connection.ops.quote_name(model._meta.db_table)
        field = connection.ops.quote_name(model._meta.get_field("json_field").column)
        with connection.cursor() as cur:
            cur.execute(f"SELECT {field} IS NULL FROM {table}")
            stored = cur.fetchall()
        is_sql_null = model.objects.filter(json_field__isnull=True).count()
        print("python=None database_null=%r isnull_count=%r" % (stored, is_sql_null))
        self.assertEqual(stored, [(1,)])
        self.assertEqual(is_sql_null, 1)

    def test_object_control(self):
        target = JSONFieldNullable.objects.create(json_field={"original": 1})
        target.json_field = {"replacement": 3}
        JSONFieldNullable.objects.bulk_update([target], ["json_field"])
        target.refresh_from_db()
        self.assertEqual(target.json_field, {"replacement": 3})
