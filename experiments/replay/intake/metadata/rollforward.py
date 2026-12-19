"""Follow the same PostgreSQL rows through an upgrade. Use a disposable lab."""
import argparse
import json

import django

from writes import configure


def follow(phase):
    from django.db import IntegrityError, connection, models

    class Original(models.Model):
        metadata = models.JSONField(blank=True, null=True, default=dict)
        note = models.TextField(null=True, blank=True)

        class Meta:
            app_label = "upgrade"
            db_table = "follow_metadata"

    def observe():
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT id, metadata IS NULL, jsonb_typeof(metadata), note
                FROM follow_metadata ORDER BY id
            """)
            return cursor.fetchall()

    if phase == "seed":
        with connection.schema_editor() as editor:
            editor.create_model(Original)
        for value in (None, models.Value(None, models.JSONField()), {"key": 7}):
            Original.objects.create(metadata=value, note="original")
        return {"seed": observe()}

    if phase in ("original", "old_client"):
        Current = Original
    else:
        class Current(models.Model):
            metadata = models.JSONField(blank=True, default=dict, db_default={})
            note = models.TextField(null=True, blank=True)

            class Meta:
                app_label = "upgrade"
                db_table = "follow_metadata"

        if phase == "migrate":
            with connection.schema_editor() as editor:
                editor.alter_field(Current, Original._meta.get_field("metadata"),
                                   Current._meta.get_field("metadata"))
            return {"migrated": observe()}

    def write(ids, tag, fields):
        rows = list(Current.objects.filter(pk__in=ids).order_by("pk"))
        if len(rows) != len(ids):
            raise ValueError("Use the same populated database for all phases")
        for row in rows:
            row.note = tag
            row.full_clean()
        try:
            affected = Current.objects.bulk_update(rows, fields=fields)
        except IntegrityError as error:
            if error.__cause__.sqlstate != "23502":
                raise
            affected = "23502"
        return [affected, observe()]

    report = {"before": observe()}
    report["read_as"] = [type(r.metadata).__name__ for r in Current.objects.order_by("pk")]
    expected = [None if phase == "original" else {}, None, {"key": 7}]
    if [r.metadata for r in Current.objects.order_by("pk")] != expected:
        raise ValueError("The SQL default, explicit null or stored payload changed")
    full = ["note", "metadata"]
    report["clean_pair"] = write([1, 3], "clean-" + phase, full)
    report["mixed_pair"] = write([2, 3], "mixed-" + phase, full)
    report["only_note"] = write([2, 3], "note-" + phase, ["note"])
    if [r.metadata for r in Current.objects.order_by("pk")] != expected:
        raise ValueError("A write changed a metadata payload")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=(
        "seed", "migrate", "original", "old_client", "candidate", "retry",
    ))
    phase = parser.parse_args().phase
    configure()
    print(json.dumps(dict(version=django.get_version(), phase=phase, **follow(phase))))
