"""Two previously observed consequences. Run separately from the maintainer's choice."""
import json
import django
from django.conf import settings

settings.configure(INSTALLED_APPS=[], SECRET_KEY="offline",
                   DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}})
django.setup()
from django.db import connection, models
from django.db.models import Case, JSONField, When, Value


class Item(models.Model):
    data = models.JSONField(null=True)

    class Meta:
        app_label = "signal"


with connection.schema_editor() as editor:
    editor.create_model(Item)

item = Item.objects.create(data={"before": True})
item.data = None
assert Item.objects.bulk_update([item], ["data"]) == 1
item.refresh_from_db()
assert item.data is None
with connection.cursor() as cur:
    cur.execute('SELECT data IS NULL FROM signal_item')
    sql_null, = cur.fetchone()
assert bool(sql_null) == Item.objects.filter(data__isnull=True).exists()

Item.objects.all().delete()
Item.objects.create(data=Value(None, JSONField()))
Item.objects.create(data=None)
Item.objects.create(data={"before": True})
with connection.cursor() as cur:
    cur.execute('SELECT data, data IS NULL FROM signal_item ORDER BY id')
    assert cur.fetchall()[:2] == [("null", False), (None, True)]


def choose():
    return Case(When(data=Value(None, JSONField()), then=Value({"selected": True}, JSONField())),
                default=Value({"selected": False}, JSONField()), output_field=JSONField())


def picked(qs):
    return [i for i, value in enumerate(qs, 1) if value["selected"]]


ordered = Item.objects.order_by("pk")
read = picked(ordered.annotate(choice=choose()).values_list("choice", flat=True))
assert read == [1]
assert Item.objects.update(data=choose()) == 3
wrote = picked(ordered.values_list("data", flat=True))
print(json.dumps(dict(database_null=bool(sql_null), read=read, wrote=wrote)))
