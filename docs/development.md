# Try a development build alongside stable

Leave routine work on the verified `commonbasis` command. To try an intermediate revision, invoke its separate `commonbasis-dev` executable by path. Returning to stable is just the next call to `commonbasis`. There is no development service, selector in the database or change to the scheduled command.

For an optional local SQL investigation, see [Revisit an investigation](investigation.md). It requires a separate invocation.

## Prepare a trusted revision

1. Check the source and dependencies you intend to run. Record the full commit, the stable client's `version` (including `install` and `build`), project UUID and independently verified [destination](cli.md#verify-a-project-destination). Keep the stable rollback build available.
2. Use a clean worktree and a **different Cargo target directory for each revision**. From the worktree root, run the following command. The explicit target directory overrides a shared `CARGO_TARGET_DIR`.

```sh
cargo build --locked --release --features development --bin commonbasis-dev --target-dir target/dev
```

3. Run `./target/dev/release/commonbasis-dev version` (PowerShell accepts the same path with `.exe`). Require `channel` equal to `development`, a null `install`, the expected commit, clean tree, native target and a compatible schema. Check the file SHA-256 against `build` with `shasum -a 256` or `Get-FileHash`. If any check fails, stop. In particular a shared Cargo cache can give the second worktree the first executable.
4. Exercise a disposable home and project first. Keep a verified copy per revision outside the build and managed installation trees. Invoke it explicitly or put just its containing directory on the current shell's PATH. Keep the ordinary home and profile for authorized project use. Do not run a migration or change the shared profile to make an intermediate build work.

The development target identifies itself in `--version`, omits unavailable switches from its command list and refuses `install`, `upgrade` and `rollback`. It also refuses the staged version probe if passed to a stable installer's `upgrade --from`. These checks prevent accidental switches. **A development client has the caller's normal project permissions.** Start with reads. Project writes, publication and deployment still require their own authority.

## Use the existing profile

**Windows.** Keep the same Windows logon, CommonBasis home and profile. Use each verified `commonbasis-dev.exe` directly. A missing managed credential or unexpected destination stops the check. Keep the original profile intact.

**Mac.** Only sign a build you deliberately choose for real work. Use a separate Apple Development identity and fixed identifier. Keep the [release workflow](macos-signing.md) separate. Code signed under the same authorized identity and identifier may gain access to the profile. Avoid automatic signing of arbitrary checkouts.

Choose the fingerprint of the intended **Apple Development** identity from `security find-identity -v -p codesigning`. Set `DEV_ID` to that certificate fingerprint and `DEV` to the private copy of the verified executable. Sign that copy only. Stop on any error.

```sh
codesign --force --sign "${DEV_ID:?}" --identifier com.lossyrob.commonbasis.dev --options runtime --timestamp=none "${DEV:?}"
codesign --verify --strict -R="identifier \"com.lossyrob.commonbasis.dev\" and anchor apple generic and certificate leaf = H\"$DEV_ID\"" "$DEV"
codesign -d -r- "$DEV"
shasum -a 256 "$DEV"
"$DEV" version
```

Signing changes the digest. Recheck the signed copy's identity and version, and retain its new digest. Follow the [unattended Keychain procedure](cli.md#unattended-keychain-reads). If needed, the operator may approve the first verified client for the specific item in macOS. Leave prompts disabled for the second build and the return. A new prompt, a lock or an unavailable item leaves continuity unproved. Keep using stable.

## Compare real work

Use fresh processes in the order stable → A → B → A → stable. With the same verified backend, project, destination and session label, run a useful `context --source PATH --at PIN` on each. On Mac include `--unattended-keychain`. Compare the outputs for a lookup whose behavior should be unchanged. Verify that both stable launcher names still report the original selection and rollback.

Read `activity --session-filter LABEL` on that project. Check all pages at one cutoff. Compare the five calls' status, pin, `client.name`, `client.commit`, `client.tree`, `client.target` and `json_sha256`. Use a client with the updated reader for `activity --html FILE`. Its private timeline shows a short revision and call details show the full one. Older exporters still include client metadata in the JSON. Search for a commit to isolate its calls. Use the recorded `version` results for exact file digests. Activity identifies the compiled target and revision. It cannot distinguish two signed copies of the same source or prove that a caller used the response. A managed launcher can report either `simplex` or `commonbasis` depending on its selected payload.

## What was checked

The [native operations test](../tests/operations.py) checks both directions of accidental switching, reads the same pin from both clients and compares the exported activity with the stored attempts.

On one Mac, a locally self-signed A worked unattended after approval, even when copied to a different directory. B had the same identifier, leaf certificate and designated requirement but could not read unattended. [Apple's Keychain implementation](https://github.com/apple-oss-distributions/Security/blob/main/securityd/src/clientid.cpp#L176-L274) can still assign a separate partition per code hash. A matching designated requirement alone does not establish continuity.

On the same Mac, [the Apple Development check](https://github.com/lossyrob/commonbasis/pull/192#issuecomment-8114523795) succeeded. After initial approval for A, two unattended reads passed. Stable `4321bb3` → A `a338409` → B `f402fa8` → A → stable returned the same two reviewed links and identical output digests at one pin. B needed no further approval. Both stable names retained the original selection and rollback. A third development revision, `8388388`, also read unattended and exported all five calls through the separate development command.

This checks one user, Mac and signing identity. Recheck after certificate changes. Windows profile continuity and a signed upgrade of the managed release each need their own evidence.
