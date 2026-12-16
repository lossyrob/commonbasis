# Reproduce the Hadoop transfer

[Results and scoring key](../../docs/iterations/54-transfer.md) · [Fixed case](https://github.com/lossyrob/simplex/issues/44)

## Create the dated view

Use Python 3.9+ from the Simplex root. Keep downloads outside the checkout. The four [Apache lists and months](https://hadoop.apache.org/mailing_lists.html) below are the scope of the reconstruction. Do not execute upstream code. Time is UTC.

```sh
scripts="$PWD/experiments/replay"
data="$(mktemp -d)"
cd "$data" || exit 1
fetch_list() {
  curl -fsSL --compressed "https://lists.apache.org/api/mbox.lua?list=$1&domain=hadoop.apache.org&d=$2" -o "$3$2.mbox"
}
fetch_list common-issues 2017-11 issues
fetch_list common-commits 2017-11 commits
fetch_list hdfs-issues 2017-10 hdfs
fetch_list hdfs-issues 2017-11 hdfs
curl -fsSL https://codeload.github.com/apache/hadoop/tar.gz/782ba3bf9da52699b27405a3f147464975d1df99 -o hadoop.tgz
python3 -B "$scripts/hadoop.py" . view
```

The [builder](hadoop.py) verifies the tree archive and canonical cut of each list before writing a task. Keep only a successful `view/` in a separate offline workspace with no parent, repository, history, network or scoring access. The script creates files and cannot enforce those restrictions. This sample supports reconstruction of public documents. Search permissions, private discussions, omitted lists, and an exact historical checkout are unknown.

For each record require both the sender date and the first archive receipt by 2017-11-22 17:13:08. For commits, `-0000` indicates a UTC instant with unknown sender locality under [RFC 5322 section 3.3](https://www.rfc-editor.org/rfc/rfc5322.html#section-3.3). The latest eligible explicit `Branch: refs/heads/trunk` commit notice we recovered was `acd7348843364008ba405f8178c15ccc@git.apache.org` at 04:43:52. The next notice in that pair concerned branch-3.0.

| Archive | Retained | Removed |
| --- | ---: | ---: |
| Common issues, November | 1,138 | 294 |
| Common commits, November | 1,029 | 285 |
| HDFS issues, October | 3,020 | 0 |
| HDFS issues, November | 1,616 | 492 |

For an independent check, I used Python's `mailbox.mbox` on macOS to emit only early messages before rebuilding, preserving the earlier raw bytes. Comparing SHA-256 by relative path yielded 11,211 matching files and 209,766,496 bytes including 11,206 regular source files. The following offline check avoids host line-ending translation. Run in the same temporary directory. Treat any digest mismatch as a reason to inspect the inputs.

```sh
mkdir early
cp hadoop.tgz early/
python3 -B - <<'PY'
from datetime import datetime, timezone
from email.parser import BytesHeaderParser
from email.utils import parsedate_to_datetime
from pathlib import Path
import re
limit = datetime(2017, 11, 22, 17, 13, 8, tzinfo=timezone.utc)
for path in Path(".").glob("*.mbox"):
    with (Path("early") / path).open("xb") as out:
        for raw in re.split(rb"(?m)(?=^From MAILER-DAEMON )", path.read_bytes()):
            if not raw:
                continue
            m = BytesHeaderParser().parsebytes(raw)
            sent = parsedate_to_datetime(m["Date"].replace(" -0000", " +0000"))
            receipt = parsedate_to_datetime(m["Received"].split(";")[-1])
            if sent <= limit and receipt <= limit:
                out.write(raw)
PY
python3 -B "$scripts/hadoop.py" early isolated
diff -qr view isolated
```

## Check mentions

```sh
python3 -B "$scripts/mailkeys.py" view/*.mbox
```

Count each uppercase ticket and Message-ID once per pair. Search the subject and plain body after mail decoding. The [diagnostic](mailkeys.py) found 1,161 keys, 11,779 decoded pairs, 128 raw-only and three decoded-only pairs. The same check on the [Flink view](../../docs/iterations/53-flink.md) found 2,242 pairs with no differences. A mention can be a quote or an incidental reference.

Hadoop decoding took 3.77 s. The timed comparison held the decoded bytes in memory. Median of five index builds was 352 ms. Median of eleven exact scans for HDFS-12588 with a literal prefilter and word boundaries was 18 ms. A lookup in the built dictionary took under 0.01 ms. Reindexing the one added notice after decoding took 0.014 ms (median of 51). Merging its two pairs into the previous index gave the same mapping as a fresh build. This tests insertion alone. Downloads, decoding, persistence, access changes, deletions, scoring and reasoning cost are outside that comparison. The four list downloads plus the source archive total about 106 MB. The independent early build took 3.64 seconds locally.

## Investigator only

The worker view contains the notices and trunk source. The October 20 update `JIRA.13106896.1507109066000.18155.1508509260548@Atlassian.JIRA` reports a change in logging and proposes a separate parser change. Credit that observation as the author's account. The view has no attachment bodies or separate branch trees. **Never require verification of patch internals, patch applicability or branch-only behavior from that view.** A question asking for the named patch and target version is a defensible answer. The extra material below tests maintenance separately. Supplying it later cannot earn initial discovery credit.

- The earlier review on the HDFS issues list mentions patch 003. Its [attachment](https://issues.apache.org/jira/secure/attachment/12891088/HDFS-12588-HDFS-7240.003.patch) has SHA-256 `c33038d1a3e68fbb24c3c939f5ebebc2263d8d42f75aebe7692322eb17093f9e`. For 004 the [attachment](https://issues.apache.org/jira/secure/attachment/12893268/HDFS-12588-HDFS-7240.004.patch) has SHA-256 `cc11e63f2bee8ae4a89bb53d3364466a4081ce6746e26982edfc7e5e6a550116`. These are checksums of current fetches. Dated links and internal file hashes corroborate the reading. We have no contemporary digest for the complete attachments.
- The [October tree](https://github.com/apache/hadoop/tree/0fb394b7915aca89e1a6faafc24e4aad5862e61d) was announced on common-commits on October 19. The [November tree](https://github.com/apache/hadoop/tree/a20a3fefbe9daf606625dec453d16812aab17b9a) was announced on November 21. Both identify HDFS-7240. The Message-IDs are in [the replay](hadoop.jsonl). The October commit is a verified compatible base. We cannot identify the author's checkout.
- For each tree, in a disposable directory with its original paths, run `git apply --check /absolute/path/to/004.patch`. Compare `git hash-object` on the four paths to the old prefixes in the patch's `index` lines. The October tree passed. Applying there gave all four new prefixes, and the reverse check passed. A copy without the executable bit on the hdfs script produced a mode warning. The November tree failed on the script and both managers. A failure to apply alone cannot establish that the work was abandoned, superseded or delivered.

Run the existing Simplex reader from the repository root. The annotations are the investigator's later interpretations. Remove `--withhold review` for the complete annotated view. Try `p4` or `novBase` instead.

```sh
cd experiments/replay
python3 -B view.py reconstruct 2017-11-22T17:13:08Z --history hadoop.jsonl
python3 -B view.py annotated 2017-11-22T17:13:08Z --history hadoop.jsonl --annotations-at 2026-12-17T00:00:00Z --withhold review
python3 -B changes.py annotated 2017-10-18T00:00:00Z 2017-10-21T00:00:00Z --history hadoop.jsonl --notes-start 2026-12-17T00:00:00Z --notes-end 2026-12-17T00:00:00Z --basis
```
