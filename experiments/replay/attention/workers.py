"""Optional PostgreSQL lab. Run in a disconnected container on a fresh cluster.

Use separate processes for seed (4.2.20), before (4.2.20), migrate (5.2.1),
old (4.2.20) and new (5.2.1). See README.md. No application code is loaded.
"""
import argparse
import json
import os


def run(phase):
    if os.environ.get("PGHOST") != "/tmp" or os.environ.get("PGDATABASE") != "simplex_attention":
        raise SystemExit("Use only the disposable lab described in README.md")
    import django
    from django.conf import settings
    from django.db import IntegrityError, connection, models, transaction

    version = "5.2.1" if phase in ("migrate", "new") else "4.2.20"
    if django.get_version() != version:
        raise SystemExit(f"Expected Django {version} for {phase}")
    settings.configure(DATABASES={"default": {
        "ENGINE": "django.db.backends.postgresql", "NAME": "simplex_attention", "HOST": "/tmp"
    }}, INSTALLED_APPS=[], SECRET_KEY="offline")
    django.setup()

    class Row(models.Model):
        quantity = models.PositiveIntegerField(default=1)
        price_override = models.DecimalField(max_digits=12, decimal_places=3, null=True, blank=True)
        first_name = models.CharField(max_length=32, default="before")
        metadata = models.JSONField(blank=True, null=True, default=dict)
        private_metadata = models.JSONField(blank=True, null=True, default=dict)

        class Meta:
            app_label = "probe"
            db_table = "probe_rows"

    if phase == "seed":
        with connection.schema_editor() as editor:
            editor.create_model(Row)
        for field in ("metadata", "private_metadata"):
            for value in (None, models.Value(None, models.JSONField()), {"keep": "yes"}):
                Row.objects.create(**{field: value})

    if phase in ("migrate", "new"):
        # Define the actual fields on a separate concrete model. No custom encoder.
        class Updated(models.Model):
            quantity = models.PositiveIntegerField(default=1)
            price_override = models.DecimalField(max_digits=12, decimal_places=3, null=True, blank=True)
            first_name = models.CharField(max_length=32, default="before")
            metadata = models.JSONField(blank=True, db_default={}, default=dict)
            private_metadata = models.JSONField(blank=True, db_default={}, default=dict)

            class Meta:
                app_label = "probe"
                db_table = "probe_rows"

        if phase == "migrate":
            with connection.schema_editor() as editor:
                for name in ("metadata", "private_metadata"):
                    editor.alter_field(Updated, Row._meta.get_field(name), Updated._meta.get_field(name))
        current = Updated
    else:
        current = Row

    def read():
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT id, quantity, first_name, metadata IS NULL, jsonb_typeof(metadata),
                       private_metadata IS NULL, jsonb_typeof(private_metadata),
                       metadata::text, private_metadata::text, price_override::text
                FROM probe_rows ORDER BY id
            """)
            return cursor.fetchall()

    initial = read()
    print(json.dumps(dict(phase=phase, django=version, initial=initial)))
    if len(initial) != 6 or [r[0] for r in initial] != list(range(1, 7)):
        raise ValueError("Expected six probe rows in a fresh database")
    if phase in ("seed", "migrate"):
        return

    def check(case, ids):
        with transaction.atomic():
            rows = list(current.objects.filter(pk__in=ids).order_by("pk"))
            if [r.pk for r in rows] != ids:
                raise ValueError("Missing test rows")
            if case == "name":
                fields = ["first_name", "metadata", "private_metadata"]
                for row in rows:
                    row.first_name = "after"
                    row.full_clean()
            else:
                fields = ["quantity", "price_override", "metadata"]
                for row in rows:
                    row.quantity += 1
                    if case == "supplied":
                        row.metadata = {**(row.metadata or {}), "added": "yes"}
                if case == "narrow":
                    fields.remove("metadata")
            try:
                with transaction.atomic():
                    result = current.objects.bulk_update(rows, fields)
            except IntegrityError as error:
                if error.__cause__.sqlstate != "23502":
                    raise
                result = "23502"
            observed = [r for r in read() if r[0] in ids]
            transaction.set_rollback(True)
        if read() != initial:
            raise ValueError("Probe modified the next probe's input")
        return dict(phase=phase, case=case, ids=ids, result=result, observed=observed)

    for case in ("omitted", "supplied", "narrow", "name"):
        for ids in ([1, 3], [2, 3], [5, 6]):
            print(json.dumps(check(case, ids)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["seed", "before", "migrate", "old", "new"])
    run(parser.parse_args().phase)
