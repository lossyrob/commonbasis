# August replay records

[Read the result](README.md) · [Task text, inputs and effort](study.json) · [Record excerpts, messages, decisions and zero-context patches](observations.json)

## What was available

The study used nine public archives totaling 4,230 files and 51,377,744 bytes. Find the [commits and content checks](trees.json) by project name. Each was the first commit returned on the default branch by the GitHub commits API with `until=2024-08-18T23:59:59Z&per_page=1`. A tree digest hashes the concatenation, in sorted Python Path order, of each relative POSIX path in UTF-8, a zero byte and the raw SHA-256 digest of the file. No checkout conversions. Each desk had ordinary files after preflight found that recursive searches could skip a symlink.

The queue used GitHub issue search across the nine repositories with `created:2024-08-12..2024-08-25`, including PRs. Sort by creation time then URL. For nine renamed items we used the earliest available rename event's previous title. No later bodies or comments. Each line is creation time in UTC, URL and trimmed opening title separated by single spaces and terminated with LF. The archive gives title hashes, URLs, dates and the two queue checksums. It does not redistribute the upstream sources, issue text or the CLI's quoted evidence passages. Later edits to GitHub history could prevent reconstruction. The week-two service bulletin is a coordinator summary, including an explicit opt-in suggestion from the provider. It both selects and highlights an incoming change. No natural monitor discovery or historical feed completeness is implied.

The [assignments](study.json) use local path placeholders. Substitute one desk path and one format per role, omitting an empty format. The roster, instructions, queue and project versions remained fixed except for the stated additions. Times are appointments in a simulation. We neither rationed simulated minutes by tool usage nor inferred real response latency. These were separate work directories with boundaries by instruction. No session had upstream authority.

| Appointment UTC | Tasks and inputs |
| --- | --- |
| Aug 18 | Pine and Larch used the prior task, their respective formats, the README, index and first 28 titles. Pine wrote 5,891 bytes. Larch used a pinned local SQLite CLI and left five reviewed claims at revision 5 through event 10. |
| Aug 26 09:00 | Slate, Maple, Larch reader and Oak used monitor with formats slate, maple, cliff and oak respectively. Add 30 titles, service bulletin, duty and the applicable handoff. Maple had Pine's text. Oak had 26,053 bytes from the Larch view, including evidence, formatted as JSON per change without the project field. No selection by relevance. |
| Aug 26 13:00 | Dune, Cedar, Reed, Elm and Spruce used owner with the shared project name, a writable snapshot and appointment in place of duty. Each had the full week-two sources. Mail contained only the exact dispatch to this owner from the agent identified in the record, if any. Only test appointments delivered mail. |
| Aug 30 20:00 | Tide, Kite, Haze, Ice, West and Gull used friday with the named project. The same frozen sources and appointment, with the original CLI duty dispatch and local selection observation where specified. The input was identical across the two message conditions except for that observation. No actual tag was inferred. |
| Separate branch from Aug 26 17:00 | Indigo and Moss used upkeep on Larch and Pine respectively with the shared Elm tree, its message and plan under pending. Neither had lab results or the other four proposals. Both authored their own updates. The CLI went to revision 9 through event 18, the Markdown file to 6,708 bytes. |
| Aug 30 21:00 on that branch | Rain, Fen and Rill used return with their named format, review, the same pending files, a successful local step summary and a runnable input. Rain got no additional handoff. Fen got Moss. Rill got Indigo. The lab reproduces Elm's checked reporting block on the one and three inputs in [report.py](report.py) with the files under RUNNER_TEMP/coverage-data. It accepts a minimum, default 77, logs stdout and stderr and returns the shell status. The lab explicitly draws attention to this input. |

Each of the 22 subject sessions started fresh with GPT-6.2 Sol and medium reasoning explicitly selected. Driver, preflight, direction, verification and PR reviewers used session defaults with no independent model or effort confirmation. No tokens or prices were metered. The effort triples give role, reported tool calls where available and partial byte notes. Source availability, stdout bytes and bytes read differ. The CLI was the local build from [2dba535](https://github.com/lossyrob/commonbasis/tree/2dba535), with matching Rust sources and skill at the research base. The wrapper pinned one local destination. Its successful first preparation calls returned 148,999 bytes across 18 invocations. The preparer also reported one unsupported attempt. The next duty reader received 55,607 bytes across three reads. Excluding Driver checks, the update used 14 calls and 268,917 output bytes. Rill's four reads returned 157,888 bytes. An attempted copy to a new location failed the destination check. We preserved the original, continued there and confirmed its read matched. No live state changed.

## Reproduction

The ordinary checkpoint checks the records offline. The following optional local probes execute code and are separate from it. Use a disposable directory with no project credentials or service access. In the commands below, `study` points to this directory and the three source directories contain unmodified GitHub tarballs extracted with the containing folder stripped.

- [old](https://github.com/actions/upload-artifact/tree/834a144ee995460fba8ed112a2fc961b36a5ec5a) · [new](https://github.com/actions/upload-artifact/tree/50769540e7f4bd5e21e526ee35c689e35e0d6874) · [tools](https://github.com/jupyterlab/maintainer-tools/tree/3becc873eb192cc039d37547d34495dfdf80e8af)
- Node 22.14.0, CPython 3.12.13 with coverage 7.6.1, macOS and Bash. Use an empty destination for the selector file. Debug messages on stdout are separate. The initial stdout capture included them and was rerun with separate output.

```sh
node "$study/select.cjs" old new local.json
cmp local.json "$study/selected.json"
python -I "$study/report.py" > local-report.json
cmp local-report.json "$study/report.json"
python -I "$study/candidates.py" tools
```

The first script checks four bundle digests and substitutes the embedded search module for each action entry point. It calls the real selectors on synthetic paths, including a directory representing the merge extraction. Null means no incoming artifact. An empty array at merge means none of the downloaded files were selected. No hosted upload, job or release runs. The [separate inventory](file-list.json) records the verifier's wider sample after modeling each staging layout, including two hidden markers. The local controls do not establish the complete asset requirements of a release.

The second script models the original report block with its two flag variants. The third reconstructs the four revised reporting actions from the public base and stored diffs, verifies exact candidate hashes and executes only the reviewed reporting blocks. The [independent readings](checks.json) used two valid coverage databases with distinct line sets, or an empty directory. Verification checks the union against the combined database and runs a separate noninteractive threshold command. Empty input tests start at the reporting step. Reed's count input is set to two for this check. No claim about the caller's default count. The verifier reported 13 tool calls. Initial diagnosis used a smaller fixture with a 43% single input and a different Python version. The retained controls include a two-input low score to rule out a check on just the count.
