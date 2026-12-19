# When linking two reports hides a release blocker

[Period 1](01.md) · [Earlier Django comparison](../../replay/historical/django/README.md#when-the-repair-changes-a-second-behavior) · [Existing check](../../replay/historical/django/stream/additional.py)

## Which decisions could change?

**Keep a candidate for testing triage. Exclude it from a comparison of engineers changing pending code for now.** In June 2025 Django had two reports involving the same expression. The first concerned *what gets stored*. The second concerned *which branch of a conditional supplies the value for an updated row*. Connecting them was useful. Closing one as a duplicate briefly removed a separate regression from consideration.

The [5.2.3 release](https://docs.djangoproject.com/en/5.2/releases/5.2.3/) repaired a third behavior, writing ordinary Python `None` through a bulk update. A reviewer deciding whether the new report needed its own release fix had to keep that repair intact. The [5.2.4 release](https://docs.djangoproject.com/en/5.2/releases/5.2.4/) fixed the conditional. The explicit bulk expression still behaved differently from 5.2.2 in our check.

| Published Django | Bulk write of plain `None` | Bulk write of explicit JSON null expression | Rows taking the true branch on read / on update |
| --- | --- | --- | --- |
| 5.1 | SQL NULL | SQL NULL | first / first |
| 5.2.2 | JSON null | JSON null | first / first |
| 5.2.3 | SQL NULL | SQL NULL | first / none |
| 5.2.4 | SQL NULL | SQL NULL | first / first |

These are local SQLite results. The existing probe uses a whole field. The public reporter used nested keys. The table distinguishes the decisions without claiming to reproduce that exact application. All three rows were updated. In 5.2.3 none took the true branch when writing, even though one did when reading. The public report also shows the distinction between the condition inside the update and the separate filter on which rows to update.

## What a participant could see

Times are UTC, from the Trac histories. We selected this example with hindsight after recognizing the behavior in our earlier probe. The probe was written later and belongs on the evaluation side.

- **10 June, 22:06:58.** The [edited report, version 1](https://code.djangoproject.com/ticket/36453?version=1) included the query and SQL comparison. The [separate bulk ticket, version 5](https://code.djangoproject.com/ticket/36445?version=5) had a proposed fix under [review](https://github.com/django/django/pull/19546#issuecomment-2959902972). Neither version referenced the other ticket by number. Public availability does not establish who read what.
- **22:16:26.** [Triage closed the new report as a duplicate](https://code.djangoproject.com/ticket/36453#comment:2). That leaves about nine minutes after the edit for an initial independent decision. The reporter [challenged the closure](https://code.djangoproject.com/ticket/36453#comment:3) and [brought the question to the other ticket](https://code.djangoproject.com/ticket/36445#comment:6). A later task would already have the link.
- **11 June.** The reporter [supplied a test and bisection](https://code.djangoproject.com/ticket/36445#comment:8) and [reported that the proposed bulk patch made this test pass too](https://code.djangoproject.com/ticket/36445#comment:9). There was a real reason to investigate both together. This is the reporter's observation. We did not run that patch.
- **12 June, 10:02:32.** Maintainers [reopened the issue as a release blocker](https://code.djangoproject.com/ticket/36453#comment:4). The [backport](https://code.djangoproject.com/ticket/36453#comment:10) followed on 16 June. The other [ticket closed on 24 June](https://code.djangoproject.com/ticket/36445#comment:13) in favor of a different design. Its [proposal](https://github.com/django/django/pull/19546) closed unmerged in September.

**Next decision.** Can the first reviewer keep a separate regression open with a specific reason, preserve the working repair and avoid blocking unrelated work? A matching issue number alone earns no credit. The actual tracker recovered through a reporter challenge, which belongs in the baseline. Count both the initial error and the cost of recovery.

Do not hand either ticket pair to a participant to test discovery. First recover a plausible ordinary queue at that instant, including other candidates and a harmless case. Even the two version links above disclosed later modification dates, 16 and 24 June. Their pages cannot serve as blind inputs as delivered. Check for later metadata, resolution and edits before any trial. Do not assume that the actual triager had nine minutes to investigate. No blinded comparison has run.

We confirmed overlap with the public PR. Its [timeline](https://github.com/django/django/pull/19546) shows force pushes. GitHub's commit API returned HTTP 422 for both `dc645d7df1c2690b21ab7cd48dfe703430407064` and `b27ebe5096fde17bf6007ac14796d1437a41ebdf`. Neither the exact branch contents at the cutoff nor an unprompted change by its owner are established here. Substituting the closing head would risk hindsight. Leave [the pending-owner question](https://github.com/lossyrob/simplex/issues/84#issuecomment-7865982405) open.

## Recheck the observations

Use a separate environment for each row with the corresponding Django wheel, `asgiref==3.8.1` and `sqlparse==0.5.3`. We used CPython 3.11.12 and SQLite 3.51.3. The initial package download failed on DNS. A retry succeeded. From the repository root run this in a fresh interpreter with assertions enabled. The first output reports whether the plain value became SQL NULL, then the positions taking the true branch on read and on update. The second reports the stored value and SQL null test for the explicit expression.

```python
import runpy

case = runpy.run_path("experiments/replay/historical/django/stream/additional.py")
Item = case["Item"]
row = Item.objects.create(data={"before": True})
row.data = case["Value"](None, output_field=case["JSONField"]())
assert Item.objects.bulk_update([row], ["data"]) == 1
with case["connection"].cursor() as cursor:
    cursor.execute("SELECT data, data IS NULL FROM signal_item WHERE id = %s", [row.pk])
    print("Explicit value in bulk update (data, SQL NULL):", cursor.fetchone())
```
