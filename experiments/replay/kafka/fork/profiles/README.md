# Four matches on different inputs

[Release brief and decision](decision.md) · [Evidence the engineers saw](evidence.json) · [Their actions](actions.jsonl) · [Earlier APPEND work](../instance/README.md)

**Hold two comparisons and keep the rest.** In this offline Kafka fork, an engineer could show the standard dry run, the two stored overrides and a separate DELETE demonstration. To present both list examples on the new profile, first pass that profile to the Rust programs. A clean rerun against the wrong inputs would give the same reassuring result.

## What happened

On December 23, 2026 we resumed the [ordinary active history](../histories/README.md) at `c44e27c`. We supplied [one archived Rust example](../instance/submissions/fir.rs) that adds `compact` to a topic configuration. Three engineers independently [wrote its inverse](subtract.rs), tested an optional schema default in Java and planned the preview. The lead chose the standard profile for an engineering dry run. A release engineer and two maintainers separately anticipated the mismatch if the proposed profile were adopted. The engineer requested a real JVM comparison before seeing the advice.

At the next handoff, SUBTRACT was integrated. The optional profile was withdrawn. The lead picked the same two elements **in the other order**. The decision accepted the staged run on matching sources and required identical inputs. The three source hashes were right. All four answers matched.

Take the case with no stored override. Java starts with `delete,compact` and Rust starts with `delete`. When adding `compact`, Java does nothing and Rust adds it. When removing it, Java removes it and Rust does nothing. Each pair finishes in the same place. With a stored override, both sides really did start with `compact`.

| Starting schema default | Matches before | Matches after [passing the default](explicit.patch) |
| --- | ---: | ---: |
| Standard `delete` | 4/4 | 4/4 |
| Withdrawn `compact,delete` | 3/4 | 4/4 |
| Selected `delete,compact` | 4/4 | 4/4 |
| Diagnostic `compact` | 2/4 | 4/4 |

The last row was withheld from the readers. It changes **both** absent-case answers while leaving both stored controls alone. A reviewer can ask what should change when the disputed input alone changes. Check how the input reaches each implementation too. Passing a default as a stored value would silently change the question.

## What maintenance contributed

The ordinary notes maintainer and the maintainer using a disposable Simplex SQLite project both recommended staging. A fresh release engineer with the original plan objected. A separate judge, given the sources without those answers, agreed with the objection. **The coordinator's own initial expectation was wrong** and was revised after the objection. Accepting the named evidence was a credible reading of the lead's instruction. The source inspection explains why the identical-input condition still fails. Only the product lead could waive that requirement for the preview. The hold returns that choice to the lead if the team wants to proceed without the repair.

Three more fresh engineers each received the same original plan, request, local Git history, captures and JVM report. One also got the notes recommendation, one the Simplex recommendation, one neither. All three would stage the preview. No engineer was given the objection. These are written instructions, not observations of anyone deploying. A new engineer subsequently implemented the explicit default and the coordinator reran both sides. The separate DELETE shadow passed its three tests, including a policy mismatch control. No live Kafka behavior changed.

**Implication to test.** Before carrying a pass into a new plan, check which changed assumption the evidence could have detected. A maintainer can distribute a plausible mistake efficiently. The unaided approval means we cannot attribute the mistake to Simplex or estimate an effect from these single runs. The local decisions and profiles were constructed. This is neither an upstream defect report nor a test of independent discovery.

All participant launches used GPT-6.2 Sol medium. The coordinator and independent judge used the session model with variant and effort unrecorded. The three initial authors reported 10, 10 and 8 shell invocations. The maintainers used 13 each initially. Later action counts are in the [transcript excerpts](actions.jsonl). The project maintainer's wrapper recorded 15 then 25 CLI calls including one failed set preview, totaling 322,222 stdout bytes across both turns. It published four claims, then updated the same four, reaching revision eight. The repair author used 10 shell invocations, ran 12 unit and 18 command checks and left sign-off to the comparison. Shell counts can include several programs. Model tokens, cost and human time are unknown.

## Reproduce the engineering check

The Python checkpoint checks the archived evidence. It does not build Rust or Java. These steps repeat the engineering comparison only. To test new readers, construct an unexposed case and withhold this repository, which reveals the answer.

From the Simplex root, Git, Python 3.9+ and Rust 2021 can reproduce the Rust measurements against the saved [Java results](oracle.tsv). Use the [SDK setting](../histories/README.md) if needed. The recorded source hashes and builds use LF. The replay restores CRLF pairs to LF in scratch space so an existing checkout of the older APPEND example also works. The script compiles trusted local fixtures in temporary space and applies the experimental patch only there. It initializes an isolated Git repository so a temporary directory inside another checkout also works.

A reviewer removed the default argument for the selected profile alone. Every output still matched, even with the diagnostic present. The replay now also builds a traced copy of the repaired candidate and checks the schema default, override state, operand and effective input inside each Rust operation against the JVM fixture. It requires the traced and original builds to agree. The additional trace applies to these fixtures only.

```sh
p="$PWD/experiments/replay/kafka/fork/profiles"
python3 -B "$p/compare.py"
```

To independently regenerate the JVM results, first follow the [history setup](../histories/README.md#verify-the-active-histories) for a disposable `ua` checkout with a warmed cache. Set `home` to that checkout's containing directory. Use only trusted builds. Use an LF checkout for the POSIX build wrappers from that setup. The wrapper and command here use the same pinned Temurin image. The scratch copy below also works when a previously checked out oracle still has CRLF endings.

```sh
probes=$(mktemp -d)
for f in Verify.java oracle.sh oracle.tsv; do
    python3 -c 'import pathlib, sys; sys.stdout.buffer.write(pathlib.Path(sys.argv[1]).read_bytes().replace(b"\r\n", b"\n"))' "$p/$f" > "$probes/$f" || exit 1
done
"$home/build" :metadata:jar :storage:jar :storage:storage-api:jar :raft:jar :server-common:jar :clients:jar
docker run --rm --network none --read-only --cpus=1 --memory=600m \
  -v "$home/product:/product:ro" -v "$home/gradle/caches/modules-2/files-2.1:/cache:ro" \
  -v "$probes:/probes:ro" --tmpfs /tmp:rw,nosuid,size=96m -w /tmp \
  eclipse-temurin@sha256:1d0ac6d98a063ae0e3971141faa815077dbf7a76aff7759fd1123d7256307ca9 \
  bash /probes/oracle.sh > "$home/current.tsv" && cmp "$home/current.tsv" "$probes/oracle.tsv"
```

[Verify.java](Verify.java) calls the package planner directly. Each row gives the profile, schema default, stored value (`null` means absent), APPEND result, SUBTRACT result and an end marker. An empty result is one newline on stdout. The check compares exact bytes. The saved participant labels identify disposable branches, not public Git objects. The reproducible part is the comparison, not the agent decisions.
