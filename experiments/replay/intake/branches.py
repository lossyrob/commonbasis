"""Check an update's row filter, branch and effect separately in an empty lab."""
import argparse
import json
import os

import django
from django.conf import settings


def setup(postgres):
    db = {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}
    if postgres:
        if os.environ.get("PGDATABASE") != "orm_smoke" or os.environ.get("PGHOST") != "/tmp":
            raise SystemExit("Use the isolated PostgreSQL lab with an empty orm_smoke database")
        db = {"ENGINE": "django.db.backends.postgresql", "NAME": "orm_smoke", "HOST": "/tmp"}
    settings.configure(INSTALLED_APPS=[], DATABASES={"default": db}, SECRET_KEY="local-only")
    django.setup()


def probe():
    from django.db import DataError, connection, models
    from django.db.models import Case, F, Value, When
    from django.db.models.functions import Cast

    class Entry(models.Model):
        document = models.JSONField()
        marker = models.BigIntegerField(null=True)

        class Meta:
            app_label = "receiving"

    # The first two documents match the filter. Only the first takes the
    # JSON-null branch. A third document tests the filter independently.
    rows = [dict(gate=None, item=None), dict(gate=None, item=7), dict(gate=1, item=None)]
    literal = Value(None, output_field=models.JSONField())

    def arm(result, fallback):
        return Case(When(document__item=literal, then=result), default=fallback,
                    output_field=models.BigIntegerField())

    with connection.schema_editor() as editor:
        editor.create_model(Entry)
    try:
        for row in rows:
            Entry.objects.create(document=row, marker=-1)
        all_rows = Entry.objects.order_by("pk")
        eligible = all_rows.filter(document__gate=literal)
        chosen = arm(Value(1), Value(0))
        read = list(eligible.annotate(flag=chosen).values_list("flag", flat=True))
        changed = eligible.update(marker=chosen)
        written = list(all_rows.values_list("marker", flat=True))
        # Exercise the reported cast separately. A branch error can return a
        # different value on one backend and reject the statement on another.
        all_rows.update(marker=-1)
        nullable = arm(None, Cast(F("document__item"), models.BigIntegerField()))
        try:
            eligible.update(marker=nullable)
        except DataError as error:
            if connection.vendor != "postgresql" or "cannot cast jsonb null to type bigint" not in str(error):
                raise
            final = {"error": str(error).strip(), "sqlstate": error.__cause__.pgcode}
        else:
            final = list(all_rows.values_list("marker", flat=True))
        return {"django": django.get_version(), "backend": connection.vendor,
                "read": read, "updated": changed, "markers": written, "nullable": final}
    finally:
        with connection.schema_editor() as editor:
            editor.delete_model(Entry)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--postgres", action="store_true", help="use a disposable test database")
    setup(parser.parse_args().postgres)
    result = probe()
    print(json.dumps(result))
    if (result["read"], result["updated"], result["markers"], result["nullable"]) != (
            [1, 0], 2, [1, 0, -1], [None, 7, -1]):
        raise SystemExit(1)
