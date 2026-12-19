# Reconstructing the capacity study

For a quick offline check, run `python3 -B -m unittest discover -s experiments/replay -p test_pilot.py` at the Simplex root. It checks stored results only. Repeating the underlying study requires public downloads, substantial scratch space, Go and an isolated container runtime. Never execute researcher-submitted text or a project checkout on a live cluster.

## Timeline and scale

1. Copy this study directory to a private scratch directory. Set `SIMPLEX` to the absolute repository root. Verify `shasum -a256 -c early-frozen` and `shasum -a256 -c notes-frozen` here and `shasum -a256 -c frozen` inside `transfer/`. Transfer manifest digest `1925191ae7915910e9d011efbd181bbfc394a82ac1413bf332ca9e716022c049`.
2. The [catalog selection](sample.md) took each repository in the two SIGs once. For each date we used the GitHub repository commits endpoint with `until=DATE T00:00:00Z` (no intervening space) and `per_page=1`. Use the actual saved IDs to replay. Run `python3 -B materialize.py 2024-08-01 2025-07-01` against fresh destinations. Check counts and archive digests against [recorded exports](sizes.jsonl). A changed archive representation warrants checking the contents. The archive digest is separate from the pinned commit. Regular files only. No symlinks or checkout hooks.
3. [The early assignment](author.txt) used the [inventory](inventory.md) and [individual scope](inventory-order.txt) with the earlier trees. Save the three archived answers under `old-notes`. To reconstruct the automatic reading, run `PYTHONPATH="$SIMPLEX" python3 -B reading.py 2024-08-01 2025-07-01 old-notes`. Compare with [comparison.json](comparison.json). The simple extractor recognizes backtick references with a slash and dot. Original line numbers point into old sources. Only file contents are compared.
4. [Later assignment](transfer/dispatch.txt) used `python3 -B transfer/prepare.py . jobs` in the scratch copy. The materializer makes three complete, independent copies. The [map](identities.json) links the archived work to the [assignment](transfer/assignment.tsv) and [additional input bytes](transfer/input-bytes). The earlier solutions and covered products were unknown to the workers apart from their assigned inputs. The grader received shuffled identifiers, no condition mapping, a queue with 29 input references, plus the later public source. It was asked to record its initial choices before looking at the rationales and revisit them against the evidence. A worker's own writing could reveal which materials they saw.

## Disposable Go checks

The original host used Docker on ARM64 Linux guests, `CGO_ENABLED=0` and vendored packages. The runner accepts only these named scenarios. No network or host credentials are required for execution. The pinned image and a verified SDK need to be present before starting. For reproduction place the extracted Go directory from [Go 1.24.6 for Linux ARM64](https://go.dev/dl/go1.24.6.linux-arm64.tar.gz) at `sdk/go`. We checked SHA-256 `124ea6033a8bf98aa9fbab53e58d134905262d45a022af3a90b73320f3c3afd5` against the official download list. [probe.py](probe.py) pins the base container, uses read-only mounts and adds temporary Go tests via overlays.

```sh
for date in 2024-08-01 2025-07-01
do
    for repo in cluster-capacity descheduler kueue
    do
        python3 -B probe.py "$repo" "$date"
    done
done
for scenario in policy rehearse minimal loader
do
    python3 -B probe.py "$scenario" 2025-07-01
done
```

Compare semantic observations in [builds](builds/). Timing and diagnostic lines can vary. The first incomplete parser input used the runner name `loader` during execution. It is preserved as `minimal` in the combined runner. A successful Go process means that the measurements ran. It does not imply every input parsed or every pod fit.

The fake client exercises the embedded scheduler separately from the CLI parser. It uses the upstream test's node constructor. The reference templates are reduced to the CPU decision. Loader checks add an image placeholder, an image pull policy and explicitly vary validation fields. Neither path contacted a registry or deployed anything.
