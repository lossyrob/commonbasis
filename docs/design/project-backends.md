# What belongs to a project and what belongs to a machine?

Design precedents for [Simplex v0](shared-project.md#what-identifies-a-project). These tools solve different problems. The useful comparison is how a caller selects a store, then identifies something inside it.

## Telex: name the connection locally

[Telex profiles](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/src/profiles.rs) select a backend by explicit name, environment variable, configured default or implicit local SQLite. The [PostgreSQL guide](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/docs/guide/src/guides/postgres.md) keeps credentials separate from the name a caller uses.

Borrow that selection order. A profile is a local route, not a project identifier or sharing switch. Simplex should create a project only on explicit request. Losing a connection must not start a second history.

## Resolve credentials only after selection

The [managed options](../cli.md#managed-credentials) store the full password-bearing URI in macOS Keychain or Windows Credential Manager. A profile holds only a local reference and optional CA path. The alternative for automation pairs a password-free endpoint with the name of an environment variable. These are mutually exclusive. Neither registration nor selection opens a database; only the selected profile resolves credentials for a connection.

Simplex scopes each random reference to the canonical home and exact profile spelling, so two profiles differing only by case remain independent even when the store folds case. The config field (`macos_credential` or `windows_credential`) identifies the required provider. Reject a foreign reference before looking up any credential.

On macOS, pin operations to the user's [default file-based keychain](https://developer.apple.com/documentation/technotes/tn3137-on-mac-keychains). A lookup uses a fixed service and an account derived from the reference and scope. Only an explicit item-missing result allows rotation to create a new item. Update or delete the matched item directly and check the result.

Configuration writers share the existing lock. An ordinary config-save failure removes only the new credential. The credential store and config file do not share a transaction. An interruption between writes can leave an unreferenced credential. Never enumerate or delete unrelated entries to reconcile it.

Keep the platform boundary separate from authentication. The [Entra profile](../cli.md#microsoft-entra-with-azure-cli) uses a password-free endpoint and an explicit Azure CLI provider. Like [Telex's CLI credential mode](https://github.com/lossyrob/telex/blob/7aa4ee0b911e4269e076d3ed33477c149c90791e/src/credential.rs), it uses an existing sign-in and suppresses new console windows on Windows. It does not try other identities. Neither a token nor a token-bearing URI belongs in a saved profile or credential store.

## MLflow: select the store separately from the work

[MLflow Tracking](https://mlflow.org/docs/latest/ml/tracking/tracking-api/#setup-configuration) separates the tracking URI from the active experiment. Its [backend stores](https://mlflow.org/docs/latest/self-hosting/architecture/backend-store/) include SQLite and PostgreSQL. Many experiments can use one store.

Likewise, a Simplex project is a logical collection inside a backend. Test one set of project behaviors against both databases. Unlike MLflow's local database in the current directory, use a per-user default so changing repositories does not change where an agent looks.

## Kubernetes: a name can be reused

[Kubernetes contexts](https://kubernetes.io/docs/concepts/configuration/organize-cluster-access-kubeconfig/#context) give a local name to a combination of cluster, namespace and user. [Object UIDs](https://kubernetes.io/docs/concepts/overview/working-with-objects/names/#uids) distinguish successive objects that have the same name.

Borrow the distinction between name and identity, not the whole context system. If a project is recreated as `catalog`, an old pin must not resolve to the replacement. A new UUID distinguishes the two. Two agents using different profile names can still compare the project UUID they reached.

## What would justify more configuration?

Start with instructions or a session setting. If agents repeatedly select the wrong project across checkouts, revisit a repository hint or a named context. If they routinely consult several projects, first establish how to keep a reference read from changing the destination of the next contribution. Neither case requires one project per repository.
