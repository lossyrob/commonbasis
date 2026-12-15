# What could a reviewer have read then?

An early [project record](https://github.com/lossyrob/simplex/blob/7ae375e/project.json) said a worker's question prompted an editor ruling. The [correction](https://github.com/lossyrob/simplex/blob/975ad9d/project.json) says workers asked for one. No ruling was received. Both cite the **same bytes** of the [report](46-successor.md). Even perfect version checks leave a judgment about meaning.

## Reconstruct a reading

Use the [passage commands](../design/observability.md#reading-another-passage) at each commit. Start with the report, then request the corresponding observation. A correction cannot silently enter through today's project record, work queue or copy of the file. A matching digest says nothing about which passages a person or agent actually saw.

I checked the history up to `c1b2e17` before this group of changes. To repeat the selection, list commits with `git log --reverse --topo-order --format=%H c1b2e17 -- project.json`. For each, compare the facts with the first parent's project record if present. Keep IDs present in both whose record changed. This selects edits and excludes new observations.

- Across 44 commits there were 62 edits. Of 32 citing Markdown, 16 changed both wording and digest, 15 changed just the digest and one changed just the wording.
- At both ends of each Markdown edit, read the recorded reference with `--at`, then again with `--with-observations`. Compare revision, observation wording and reviewed digest against Git and the fact at that endpoint. All 64 returned the expected commit and text digest. The stored wording appeared only on request in the citation data. There were 50 distinct reference and digest pairs.
- Reading those addresses at `c1b2e17` instead would match just 20 of the 64 recorded digests. This comparison uses the project's existing section boundaries and line ending normalization. The selection favors changed passages and repeats some endpoints. It cannot estimate how often an ordinary review goes wrong.

The tests cover a local draft, broken local records, a later citation, an edited source, an absent file, an ambiguous heading and symbolic links. The shared Git reader now checks the tree entry before reading a blob. The nine earlier incoming comparisons for [pending work](48-pending.md) returned the same results with that change.

Independent review found a false absence for `./README.md`. Git returns `README.md` in its tree listing. The corrected lookup uses that spelling to find the file and keeps the original citation in the result. A regression test compares live and historical readings with this form of reference.

## What this leaves open

The report can already contain a conclusion. Reading it first might help challenge a faulty observation, just repeat the author's story or cost an extra turn without changing anything. Compare the two reading orders on real corrections and their revised versions. Check a disagreement against the underlying responses where available. Keep this separate from discovery of sources nobody thought to cite.
