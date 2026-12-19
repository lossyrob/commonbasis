"""Compare plain NULL assignments and existing data on an isolated PostgreSQL database."""
import json
import os
import argparse

import django
from django.conf import settings


def configure():
    if os.environ.get("PGDATABASE") != "orm_smoke" or os.environ.get("PGHOST") != "/tmp":
        raise SystemExit("Use the disconnected test database described in the replay notes")
    settings.configure(
        DATABASES={"default": {"ENGINE": "django.db.backends.postgresql",
                               "NAME": "orm_smoke", "HOST": "/tmp"}},
        INSTALLED_APPS=[], SECRET_KEY="offline",
    )
    django.setup()


def exercise(mode):
    from django.db import IntegrityError, connection, models

    class Entry(models.Model):
        metadata = models.JSONField(blank=True, null=True, default=dict)

        class Meta:
            app_label = "upgrade"
            db_table = "metadata_observation"

    existing = mode == "existing"
    with connection.schema_editor() as schema:
        schema.create_model(Entry)

    def read(row):
        with connection.cursor() as cursor:
            cursor.execute("SELECT metadata IS NULL, jsonb_typeof(metadata) "
                           "FROM metadata_observation WHERE id = %s", [row.pk])
            sql_null, kind = cursor.fetchone()
        row.refresh_from_db()
        return ["sql null" if sql_null else kind, type(row.metadata).__name__]

    if existing:
        before = [Entry.objects.create(metadata=value) for value in
                  (None, models.Value(None, models.JSONField()), {"tag": "intact"})]
        seeds = [read(row) for row in before]
    if existing:
        class Revised(models.Model):
            metadata = models.JSONField(blank=True, default=dict, db_default={})

            class Meta:
                app_label = "upgrade"
                db_table = "metadata_observation"

        with connection.schema_editor() as schema:
            schema.alter_field(Revised, Entry._meta.get_field("metadata"),
                               Revised._meta.get_field("metadata"))
        active = Revised
    else:
        active = Entry
    with connection.cursor() as cursor:
        cursor.execute("SELECT attnotnull FROM pg_attribute WHERE "
                       "attrelid='metadata_observation'::regclass AND attname='metadata'")
        required, = cursor.fetchone()
    result = {"version": django.get_version(), "mode": mode, "not_null": required}
    if existing:
        result["before"] = seeds
        result["after"] = [read(active.objects.get(pk=row.pk)) for row in before]

    for action in ("save", "batch", "mapping"):
        row = active.objects.create(metadata={"tag": "before"})
        row.metadata = {"tag": "after"} if action == "mapping" else None
        try:
            if action == "save":
                row.save(update_fields=["metadata"])
            else:
                active.objects.bulk_update([row], fields=["metadata"])
        except IntegrityError as error:
            if error.__cause__.sqlstate != "23502":
                raise
            result[action] = "not-null violation"
        else:
            result[action] = read(row)
            if action == "mapping" and row.metadata != {"tag": "after"}:
                raise ValueError("Mapping control changed")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("old", "existing"))
    args = parser.parse_args()
    configure()
    print(json.dumps(exercise(args.mode)))
