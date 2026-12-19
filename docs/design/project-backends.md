# What belongs to a project and what belongs to a machine?

Design precedents for [Simplex v0](shared-project.md#what-identifies-a-project). These tools solve different problems. The useful comparison is how a caller selects a store, then identifies something inside it.

## Telex: name the connection locally

[Telex profiles](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/src/profiles.rs) select a backend by explicit name, environment variable, configured default or implicit local SQLite. The [PostgreSQL guide](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/docs/guide/src/guides/postgres.md) keeps credentials separate from the name a caller uses.

Borrow that selection order. A profile is a local route, not a project identifier or sharing switch. Simplex should create a project only on explicit request. Losing a connection must not start a second history.

## MLflow: select the store separately from the work

[MLflow Tracking](https://mlflow.org/docs/latest/ml/tracking/tracking-api/#setup-configuration) separates the tracking URI from the active experiment. Its [backend stores](https://mlflow.org/docs/latest/self-hosting/architecture/backend-store/) include SQLite and PostgreSQL. Many experiments can use one store.

Likewise, a Simplex project is a logical collection inside a backend. Test one set of project behaviors against both databases. Unlike MLflow's local database in the current directory, use a per-user default so changing repositories does not change where an agent looks.

## Kubernetes: a name can be reused

[Kubernetes contexts](https://kubernetes.io/docs/concepts/configuration/organize-cluster-access-kubeconfig/#context) give a local name to a combination of cluster, namespace and user. [Object UIDs](https://kubernetes.io/docs/concepts/overview/working-with-objects/names/#uids) distinguish successive objects that have the same name.

Borrow the distinction between name and identity, not the whole context system. If a project is recreated as `catalog`, an old pin must not resolve to the replacement. A new UUID distinguishes the two. Two agents using different profile names can still compare the project UUID they reached.

## What would justify more configuration?

Start with instructions or a session setting. If agents repeatedly select the wrong project across checkouts, revisit a repository hint or a named context. If they routinely consult several projects, first establish how to keep a reference read from changing the destination of the next contribution. Neither case requires one project per repository.
