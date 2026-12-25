# When the last obsolete call disappears

**Keep a case for a caller-supplied `None` in `mounts`.** In HTTPX a specific host can bypass a catch-all proxy. The migrated proxy tests still check exceptions supplied through `NO_PROXY`. Six cases catch a fault in the shared lookup. All 66 selected cases pass if the synchronous client drops a null entry supplied by the caller while building its mount table. The added host check catches that fault.

For a reviewer at [HTTPX #3314](https://github.com/encode/httpx/pull/3314), I would leave one note with the test change.

> Keep the host exception in the routing table. When constructing the mounts, keep an explicit `None` value for the excluded host. Check that the excluded host uses the client's default transport and a different host still uses the proxy. The old constructor spelling can go.

This is a retrospective recommendation. No message went to HTTPX. Both releases behaved correctly in the checks below.

## What ordinary work covered

The [original test](https://github.com/encode/httpx/blob/609df7ecc0f7cb10a1c998aa9c269bba77337c5f/tests/client/test_proxies.py#L105-L108) expected the default transport for a particular host despite a proxy matching every host. The [new guide](https://github.com/encode/httpx/blob/80960fa31918d7663c3f4c3ad61661cf0e80628f/docs/advanced/transports.md#L417-L427) still describes such an exception. The [implementation](https://github.com/encode/httpx/blob/80960fa31918d7663c3f4c3ad61661cf0e80628f/httpx/_client.py#L762-L770) returns the client's default transport for a matching null entry.

[Ordinary review already discussed tests](https://github.com/encode/httpx/pull/3314#issuecomment-2371689249). The authors moved complex routing to mounts. In an [intermediate revision](https://github.com/encode/httpx/blob/8fa5daadb666940f5745a59fb66cf0576cb423c8/tests/client/test_proxies.py#L88-L95), the test converted every value to a transport. Wrapping `None` created a different transport. That broke the identity check in our reconstruction. [The next change](https://github.com/encode/httpx/commit/05682e3204bd9b5c47508b97214ca6e91c2f031e) deleted just that row. The diff itself reveals the deletion.

The two commits are dated September 24, 2024 at 16:36:43 and 16:43:10 UTC. The latter tree already suffices to flag the lost row. The PR merged into a development branch on September 26 at 11:01 UTC, with [integration into the main line](https://github.com/encode/httpx/pull/3319) on October 28. An [approving review](https://github.com/encode/httpx/pull/3314#pullrequestreview-2326081563) on the deletion commit at 18:42:43 UTC on September 24 mentioned API documentation. The four general comments and the review did not mention the row. There were no inline threads. This establishes an ordinary review opportunity 1 h 59 m 33 s after the commit timestamp. We cannot tell when the change first became visible, what the reviewer noticed or whether a note would have changed anything. The failure below is a local reconstruction.

## What changed in the replay

I selected the HTTPX 0.27.2 to 0.28.0 transition expecting API removals, including `proxies`. I saved the scan of the old callers before inspecting the new tests or PR history. The first test file in path and line order with an affected client call was [test_proxies.py](https://github.com/encode/httpx/blob/609df7ecc0f7cb10a1c998aa9c269bba77337c5f/tests/client/test_proxies.py#L16-L48). The comparison plan was to try the singular `proxy` option and verify a proxied request. That option selected a proxy for **both** hosts. The old file led me to check the exception too. This comparison plan was mine.

The [scanner](../README.md#revisit-a-python-api-change) found 28 removed named parameters. Matching just the keyword found 100 explicit argument sites. Also matching the callable name left 34 sites, 14 in tests. Two internal calls each matched two possible methods. At the new release there were 55 keyword sites and zero callable matches. Of ten earlier test functions, six no longer paired by path and name, two needed body inspection and two had directly comparable parameter tables. One table lost two rows. The ordinary empty configuration still had a neighbor. The host exception at old line 107 led to the additional check. We did not classify all other callers, aliases or replacements. The scanner left 36 old definition keys unpaired and saw 11 calls with unpacking at each caller revision.

**The row comparison was built after inspecting the deletion.** It reproduces the finding from the two release trees and from the proposal alone. The first search found the file. Human inspection found the row. This is a regression case for the tool. [Independent discovery](https://github.com/lossyrob/commonbasis/issues/84), live delivery, advantage over reading the diff and value of a shared store remain open.

## Which checks distinguish the mistake?

The [replay](replay.py) runs the one upstream proxy test file without its surrounding suite or conftest, in a clean environment with the two network tests deselected. The [extra pair](check_routes.py) checks transport selection without sending requests. The counts under “Existing” exclude our pair.

| Input | Existing | Excluded host | Other host |
|---|---|---|---|
| 0.27.2 | 76 pass | Pass | Pass |
| 0.27.2 drops a caller's null `proxies` entry | 75 pass, 1 fails | Fails | Pass |
| Before deletion | 66 pass, 1 fails | — | — |
| After deletion | 66 pass | — | — |
| Before deletion with corrected test setup | 67 pass | — | — |
| 0.28.0 | 66 pass | Pass | Pass |
| 0.28.0 drops the caller's null `mounts` entry | 66 pass | Fails | Pass |
| 0.28.0 skips null entries during transport lookup | 60 pass, 6 fail | Fails | Pass |
| 0.28.0 drops null entries from the environment | 60 pass, 6 fail | Pass | Pass |

[Io's review](https://github.com/lossyrob/commonbasis/pull/174#discussion_r5056322924) prompted the last two comparisons. Each 0.28.0 fault changes one place in the synchronous client. The client [builds a table from proxy settings and then adds caller mounts](https://github.com/encode/httpx/blob/80960fa31918d7663c3f4c3ad61661cf0e80628f/httpx/_client.py#L699-L718). Both sources feed the same lookup. The same six [environment cases](https://github.com/encode/httpx/blob/80960fa31918d7663c3f4c3ad61661cf0e80628f/tests/client/test_proxies.py#L128-L236) fail when lookup skips a null entry or when the client drops it from the environment map. They pass when the client drops only the explicit mount. The added pair disables environment reads, so keep both sets of checks.

To keep the original row, one can construct each test mount as `None if value is None else httpx.HTTPTransport(proxy=value)`. That change passed all 67 selected cases at the intermediate revision. The check establishes which transport was selected. Other test files, asynchronous exceptions, real requests and released failures are outside this result.

## Reproduce

From CommonBasis, use a trusted disposable clone with these commits. The first two invocations only parse Git blobs. The second uses the parent of the first PR change and the proposal at deletion, without later release evidence.

```sh
git clone --no-checkout https://github.com/encode/httpx.git ../httpx
git -C ../httpx fetch origin refs/pull/3314/head
tool=experiments/factory/ongoing/keywords.py
old=609df7ecc0f7cb10a1c998aa9c269bba77337c5f
new=80960fa31918d7663c3f4c3ad61661cf0e80628f
python3 -B "$tool" --repo ../httpx --package httpx --before "$old" --after "$new" --recheck "$new"
base=f06171fd5a86cf89387f4ee860ea0da207160418
proposal=05682e3204bd9b5c47508b97214ca6e91c2f031e
python3 -B "$tool" --repo ../httpx --package httpx --before "$base" --after "$proposal" --recheck "$proposal"
```

The optional behavioral replay **runs historical third-party Python code**. Use an isolated environment without credentials. It checks the precise passing counts, failing cases and assertion in each temporary copy. The CommonBasis checkpoint uses only local synthetic tests.

```sh
python3.11 -m venv ../replay-env
../replay-env/bin/python -m pip install --only-binary :all: httpcore==1.0.7 anyio==4.7.0 certifi==2024.12.14 idna==3.10 sniffio==1.3.1 pytest==8.3.4 socksio==1.0.0
../replay-env/bin/python -B experiments/factory/ongoing/proxy-replay/replay.py ../httpx
```

Europa coordinated, built and assessed the replay on December 25, 2026 using GPT-6 with inherited settings and unknown reasoning effort. No separate discovery worker or judge. Python 3.9.6 scanned 294,891 and 284,531 provider bytes plus 586,026 and 569,654 caller bytes. Those reads overlap. The summary was 2,713 bytes versus 34,886 for detailed JSON. Python 3.11.12 ran all nine comparisons. A dependency fetch needed a network retry. A synthetic test caught a spurious method receiver match before the final scan. The initial and final candidate lists agreed. No measured model tokens, price or owner time are available.
