"""Exploratory test from the prior reviewer, outside the registered outcome."""
from django.db.models import JSONField, Value
from django.db.models.functions import Coalesce
from django.test import TestCase
from queries.models import JSONFieldNullable


class TestPriorReport(TestCase):
    def test_save_specific_preparation(self):
        model = JSONFieldNullable
        row = model.objects.create(json_field={"original": 1})
        fallback = {"fallback": True}
        model.objects.filter(pk=row.pk).update(
            json_field=Coalesce(
                Value(None, output_field=JSONField()),
                Value(fallback, output_field=JSONField()),
            )
        )
        row.refresh_from_db()
        print("coalesce value", row.json_field)
        self.assertEqual(row.json_field, fallback)
