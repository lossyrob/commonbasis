# Recover the three catalog cuts

Use a disposable directory with a copy of this study. The scripts are for optional reproduction. The repository checkpoint reads recorded evidence offline. No cluster, real Secret, credentials, customer data or live release was used.

## Inputs

[Selection](qualification.md) · [Rule](early-rule.md) · [Release publication times](releases.tsv) · [First assignment](early.md) · [Maintenance comparison](design.md) · [Operator follow-up](timeline.md)

The first and last stable cluster chart tags available at the two 2025 cutoffs were selected separately. We used the latest one as of each date. The middle release locates when the first recovery error went away. It uses the December operator schema for the diagnostic, not the operator release available on 4 December.

| Chart tag on [cloudnative-pg/charts](https://github.com/cloudnative-pg/charts) | Commit | Local Git checkout |
| --- | --- | --- |
| cluster-v0.3.1 | `0d95029eaeeac3c4a24fb4a11df4e1f04fa7a1f5` | first/source |
| cluster-v0.4.0 | `b6d29207ccca24d02578550390168769efac3866` | mid/source |
| cluster-v0.5.0 | `9969c819040c55d5bd2581e1bef4ad967b171827` | grade/source |

Export each named history using a bundle at its tag, clone locally and remove the remote. The earlier checkout had 266 commits and the last had 314. The 11 examples did not change. There were 48 first-parent commits and 93 changed paths between the endpoints. A supplemental [old render](ancient.jsonl) at cluster-v0.1.3 (`afa12737e5129927a060f13f032100e68020768e`) used the **June** examples after selecting the later target. The named Backup failed there too. This is a diagnostic and supplies no earlier independent observation.

Use Python 3.9.6, PyYAML 6.0.3 and Git. The [Helm 3.17.3 release](https://github.com/helm/helm/releases/tag/v3.17.3) provided the Darwin ARM64 tarball with SHA-256 `89aec43ce07b06239f1bba4a6507236bb48ae487bc5065a8e254d3ce58a16997`. Put the extracted binary at `darwin-arm64/helm`. The digest in [early.frozen](early.frozen) and [recheck.py](recheck.py) is for the binary. Use only local template or version commands with a clean home, no plugins, KUBECONFIG=/dev/null and no dependency downloads or postprocessors.

1. Copy mid/source and grade/source to cluster-0.4.0 and cluster-0.5.0 respectively in the scratch directory. Run `python3 -B vintages.py` to regenerate [the render comparison](firstpass.jsonl). It uses June inputs throughout. Keep raw renders private and disposable. The comparison drops the two version label suffixes. A list or field difference by itself does not decide compatibility. Run `python3 -B routes.py` for [the fields used for routing](routes.jsonl).
2. Copy first/handoff to plain/handoff. In the copy replace `source = spec.get("externalClusters", [])` with `source = spec.get("externalClusters") or []`. This is a cheap diagnostic. It also treats other falsy inputs as absent. It is not a general validation rule.
3. Inspect the retained checks before running `python3 -B recheck.py "$PWD" first plain later/Mica later/Dune later/Peak`. The command runs each separately in fresh copies. Compare [the first two](reference.jsonl) and [the later three](handed.jsonl), excluding timings. For the second input only, the streaming example's placeholder values move to the nested keys read by the template. A separate render checks that host, user, Secret name and key match. The copies retain Git metadata. Initial isolation hid PyYAML from eight [attempts](failed-imports.jsonl). Supplying its installation parent explicitly restored the runs.
4. Each returned handoff also underwent `python3 -B -m unittest discover -s handoff` with its own working tree, local tools/helm and 0.5.0 at source/. See the recorded [Mica](Mica-tests.log), [Dune](Dune-tests.log) and [Peak](Peak-tests.log) runs.

## Downstream references

[Operator inputs](public.jsonl) · [Next operator](next.jsonl) · [Platform](platform.jsonl)

Use [public.py](public.py) with arguments `v1.26.0 v1.28.0 v1.29.0` in an empty scratch copy with the three version JSON files for data-only tree exports. Use a separate copy of the same script with its fixed project string changed from `cloudnative-pg/cloudnative-pg` to `kubernetes/kubernetes`, argument `platform` and platform.json for the Kubernetes v1.31.0 reference. Check pins and counts. No upstream project hooks or workloads ran. An archive can be repacked, so check a byte mismatch before relying on it.

[stage.py](probe/stage.py) selects the v1 schema from the published Cluster and ScheduledBackup CRDs and just the two fields in question from the renders. Run `python3 -B probe/stage.py` after rendering. The probe needs a previously installed Docker image at the digest in [checknative.sh](checknative.sh) and the [Go 1.24.6 ARM64 Linux SDK](https://go.dev/dl/go1.24.6.linux-arm64.tar.gz) with archive SHA-256 `124ea6033a8bf98aa9fbab53e58d134905262d45a022af3a90b73320f3c3afd5`. Set GO_SDK to its absolute extracted go directory and run `sh checknative.sh`. It compiles a [small projection](probe/verify.go) against the platform's vendored packages in a network-disabled container. Compare [38 outputs](nativeone.txt). This exercises two schema functions only.

## What was supplied

Every worker had a fresh workspace and the matching launch instructions with ROOT replaced by the workspace. History, where supplied, was local. This limited access by instruction and curated input. It was not a blind test of model training knowledge.

* [First author](early-launch.txt) worked only with task.md from early.md, the early chart and Helm. [First editor](editor-launch.txt) used [editor.md](editor.md), that handoff, the original task, checkout, latest.txt from first.log and Simplex project.py from 974bbd3. The later task was withheld from both. Verify [the work](before.frozen) and [the design](study.frozen).
* [Maintainers](later-launch.txt) received [refresh.md](later.md), task.md, 0.5.0 as source, the first handoff, tools, earlier.txt and latest.txt from first.log and grade.log respectively. Add the 1.26.0 and 1.28.0 source trees under operators/v1.26.0 and operators/v1.28.0, and the Kubernetes tree as platform/. Only Dune got the extra history and only Peak got reading.json. [forward.py](forward.py) takes the Simplex repository path to regenerate that view from the June record. [Check returned files](submissions.frozen).
* [Second editor](revise-launch.txt) received [revise.md](revise.md), project.py, the earlier record under prior/, the Mica workspace and the maintained check result as latest.txt. Add the 1.28.0 reference again at operator/. [Follow-up design](advance-design.md) and [checksums](transfer.frozen) preceded the next readers.
* [Final maintainers](advance-launch.txt) received [advance.md](advance.md), Mica's materials and that same last result, now with operator/ at 1.29.0. [transfer.py](transfer.py) takes the Simplex repository path and creates the two optional aids. Lake's release.md is a byte copy of the upstream release note already present inside every tree. Pine's reading is derived from the previous editor's record. [Inputs](available.frozen) include the release note digest in lieu of copying that document here. The original chart and check did not move.
