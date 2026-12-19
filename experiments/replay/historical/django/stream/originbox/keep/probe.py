"""Observe nested update values and temporal summary flags on this checkout."""

import json
from datetime import date, timedelta

import django
from django.conf import settings
from django.db import connection, models
from django.db.models.functions import Abs, Coalesce


class SaveScaledInteger(models.IntegerField):
    def get_db_prep_save(self, value, connection):
        return super().get_db_prep_save(value * 10, connection)


def observe_updates():
    class Sample(models.Model):
        document = models.JSONField()
        number = models.IntegerField()

        class Meta:
            app_label = "maintenance_probe"

    with connection.schema_editor() as editor:
        editor.create_model(Sample)

    row = Sample.objects.create(document={}, number=0)
    target = Sample.objects.filter(pk=row.pk)
    target.update(
        document=Coalesce(
            models.Value(None, output_field=models.JSONField()),
            models.Value({"fallback": True}, output_field=models.JSONField()),
        )
    )
    json_value = target.values_list("document", flat=True).get()

    target.update(number=models.Value(2, output_field=SaveScaledInteger()) + 3)
    arithmetic_value = target.values_list("number", flat=True).get()

    target.update(number=Abs(models.Value(-3, output_field=SaveScaledInteger())))
    abs_value = target.values_list("number", flat=True).get()

    return {
        "json_coalesce_update": json_value,
        "integer_arithmetic_update": arithmetic_value,
        "integer_abs_update": abs_value,
    }


def observe_summary(expression):
    resolved = expression.resolve_expression(summarize=True)
    return {
        "result_type": type(resolved).__name__,
        "result": resolved.is_summary,
        "left": resolved.lhs.is_summary,
        "right": resolved.rhs.is_summary,
    }


def main():
    settings.configure(
        DATABASES={
            "default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}
        },
        INSTALLED_APPS=[],
    )
    django.setup()

    observations = observe_updates()
    day = models.Value(date(2025, 1, 20))
    other_day = models.Value(date(2025, 1, 19))
    span = models.Value(timedelta(days=1))
    observations["date_difference_summary"] = observe_summary(day - other_day)
    observations["date_plus_duration_summary"] = observe_summary(day + span)
    print(json.dumps(observations, sort_keys=True))


if __name__ == "__main__":
    main()
