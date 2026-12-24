# Sign the macOS CLI

Use [Sign macOS CLI](../.github/workflows/sign-macos.yml) to get a trusted build of `main` between releases. The release owner chooses Apple Silicon or Intel. The workflow produces a downloadable artifact without creating a tag, publishing a release or changing an installation. [Local builds](cli.md#install-and-switch-local-builds) still work.

The macOS launcher runs the selected executable. That executable opens Keychain. The signer gives it the fixed identifier `com.lossyrob.simplex.cli` under one Developer ID team. A [compatible identity](https://developer.apple.com/documentation/technotes/tn3127-inside-code-signing-requirements/) across upgrades may preserve access. Test that separately from signature verification.

## During the CommonBasis rename

Use the current lowercase name of [repository 1494648617](https://api.github.com/repositories/1494648617).
The workflow checks the repository ID and accepts only `lossyrob/simplex` and
`lossyrob/commonbasis`. Keep the existing signing environment and identifier.
[Track the switch in #140](https://github.com/lossyrob/commonbasis/issues/140).

The signer receives one file named `simplex`. When a fresh install provides both commands,
the final job checks both managed launchers after installation, upgrade and rollback.
It writes the same verified bytes under both names in `simplex.tar.gz`. The original
`simplex.sha256` and `receipt.json` still describe that one build. An older installer
can produce a single-name package only before the switch. After the switch, a missing
`commonbasis` launcher stops the build before signing.

## Set up the signing environment once

In the original repository, restrict the [GitHub environment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) `macos-signing` to the **branch** `main`. Configure the release owner's GitHub account as the required reviewer and disable administrator bypass. Set the environment's configuration variable `APPLE_TEAM_ID` to the ten-character team ID verified against the Developer ID Application certificate. Keep signing credentials scoped to this environment.

**Decide who can sign before adding credentials.** With one owner dispatching and reviewing the same run, self-review is enabled. GitHub checks the account. An automated session with the same identity and sufficient permissions can also [approve a deployment through the API](https://docs.github.com/en/rest/actions/workflow-runs#review-pending-deployments-for-a-workflow-run). A green PR, a merge or access to the account grants no permission to sign.

In the shared-account procedure, only the release owner personally dispatches, retries and approves a signing run. Agents may prepare and review the change and report results. This relies on operator practice. For enforced separation, keep the owner's credentials away from automation, use a separate restricted identity without deployment approval or environment administration rights, and verify those restrictions before adding secrets. Leave the environment empty until the owner accepts the chosen arrangement.

On a trusted Mac, use the password-protected PKCS#12 export of the Developer ID Application identity, including its private key and intermediate. Set `P12_PATH` to the file outside the checkout. In an interactive Bash or Zsh shell with tracing off, supply the certificate by pipe and the other values at the prompts. Use a dedicated [Apple app-specific password](https://support.apple.com/en-us/102654) for notarization. Never paste credentials into an issue, chat or workflow input.

```sh
(
  set -euo pipefail
  repo=$(gh api repositories/1494648617 --jq .full_name)
  case "$repo" in lossyrob/simplex|lossyrob/commonbasis) ;; *) exit 1 ;; esac
  test -s "${P12_PATH:?Set P12_PATH first}"
  base64 -i "$P12_PATH" | gh secret set DEVELOPER_ID_P12 -R "$repo" -e macos-signing
  gh secret set DEVELOPER_ID_PASSWORD -R "$repo" -e macos-signing
  gh secret set APPLE_ID -R "$repo" -e macos-signing
  gh secret set APPLE_APP_PASSWORD -R "$repo" -e macos-signing
)
```

## Request a build

The release owner runs this command personally after reviewing the intended revision.

```sh
(
  set -eu
  repo=$(gh api repositories/1494648617 --jq .full_name)
  case "$repo" in lossyrob/simplex|lossyrob/commonbasis) ;; *) exit 1 ;; esac
  gh workflow run sign-macos.yml -R "$repo" --ref main -f target=aarch64-apple-darwin
)
```

For Intel use `x86_64-apple-darwin`. Check the run's exact commit, the workflow and its helpers before approving the signing job. Ordinary CI and PRs need no signing secrets. If a run fails, re-run **all jobs** together. Artifacts from different attempts cannot be combined.

1. The native build job checks the target, source revision and clean tree.
2. A disposable Mac checks the input digest and architecture without running the input. It signs with a secure timestamp and hardened runtime, verifies the signature and waits for Apple to accept the notarization submission. The [signing script](../.github/scripts/sign-macos.sh) changes the temporary runner's keychain search list. Never run it on a personal machine.
3. A separate native job checks the signature and exercises install, upgrade and rollback in a temporary home. It packages the exact signed bytes with their SHA-256 and a receipt. The artifact is available for up to 14 days. Only use the final `simplex-signed-…` artifact of a successful run.

## Verify before running

Use `gh run download RUN_ID -R OWNER/REPO -n FINAL_ARTIFACT_NAME` with the verified current name in an empty directory, or unpack the artifact ZIP from the Actions page there. Get the archive digest from the **package job summary** and the expected team ID from the release owner independently of the archive. In that directory, set `ARCHIVE_SHA256` and `APPLE_TEAM_ID` to those values, then run the following on macOS.

```sh
(
  set -eu
  printf '%s  simplex.tar.gz\n' "${ARCHIVE_SHA256:?}" | shasum -a 256 -c -
  tar -xzf simplex.tar.gz
  shasum -a 256 -c simplex.sha256
  if test -e ./commonbasis; then
    test -x ./commonbasis
    cmp ./simplex ./commonbasis
  fi
  requirement='identifier "com.lossyrob.simplex.cli" and anchor apple generic and certificate 1[field.1.2.840.113635.100.6.2.6] exists and certificate leaf[field.1.2.840.113635.100.6.1.13] exists'
  codesign --verify --strict --all-architectures -R="$requirement and certificate leaf[subject.OU] = \"${APPLE_TEAM_ID:?}\"" ./simplex
  cat receipt.json
)
```

Stop on any error. For a post-switch build, also stop if `commonbasis` is absent. Match the receipt's commit, target, run ID, attempt, team and signed build digest to the intended run. Confirm notarization was accepted. macOS may need network access to [retrieve the ticket](https://developer.apple.com/documentation/security/customizing-the-notarization-workflow) for a standalone executable.

For a new installation, run `./commonbasis install` from the verified package. To update an older managed installation, use the existing launcher to run `simplex upgrade --from "$PWD/commonbasis"`, then `simplex install` to add the second command. Compare `commonbasis version` with the receipt and check that `simplex version` reports the same current and previous builds. Keep the verified file for [recovery](cli.md#install-and-switch-local-builds).

## Test Keychain continuity

Use a disposable profile and one known project UUID. Follow the [unattended check](cli.md#unattended-keychain-reads) on signed build A. If approval is needed, grant it only to the verified client and item. Record the operator choice and repeat the check in two fresh processes. Upgrade to a different signed build B, then roll back to A, repeating the flagged checks at each stage **before** granting any new approval. Use the same Mac, user, home, profile and launch context. Record only the build digests, lock state, prompt counts, elapsed times and whether the expected project matched.

A move from an ad hoc build to a signed one can require an initial authorization. Only the signed A → B comparison tests whether that authorization survives a signed upgrade. Keep denied and locked checks in a disposable account. A failed read leaves the last verified project reading in place.

The workflow adapts [Telex's signing procedure](https://github.com/lossyrob/telex/blob/e7ca81d38decffe47d471730f412fe6ff90a45d4/.github/scripts/sign-macos.sh). Simplex has its own identifier and environment.
