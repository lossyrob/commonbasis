# Simplex

`simplex backend list` shows local profiles. `simplex --backend NAME project show PROJECT`
resolves a project name or UUID. Set `SIMPLEX_BACKEND` and `SIMPLEX_PROJECT`
for the examples below, or pass `--backend NAME --project UUID` on each call.
An Entra profile uses the current Azure CLI sign-in. If that fails, stop and
report it. Do not log in, switch accounts or fall back to another store.

## Read

- `simplex view` shows reviewed claims, outstanding challenges and recent threads.
  `--limit` bounds threads. Continue with `simplex view --cursor NEXT_CURSOR`.
  `simplex view RECEIPT` shows one thread. `simplex view --at PIN` replays a saved view.
- `simplex history` shows the publishing account (`reviewer`). A receipt’s `actor` is the
  submitting account. People and agents can share both. A review records
  an interpretation and does not establish who authorized an action.
- `simplex find TEXT` searches reviewed claims only. `simplex trace CLAIM --at PIN`
  follows links in both directions using the pin from the search.
- `simplex reports --pending` finds reports without a whole review or with
  `open_challenges`, even after replies. Continue with `simplex reports --cursor NEXT_CURSOR`.
  Before repeating a request, check current coverage and open challenges with
  `simplex reports RECEIPT`. Add `--at PIN` to reconstruct the earlier review.
  A whole review for one claim need not settle another.
- `simplex inbox` records arrivals, not reviews. Follow `simplex inbox --cursor NEXT_CURSOR`
  until `next_cursor` is null. Only then save `through` for `simplex inbox --after THROUGH`.
  An empty scan does not mean every report was evaluated.

## Contribute

```sh
simplex note "The run used the previous build."
simplex note "The recorded digest matches the new build." --challenges RECEIPT --source run.log --revision build-9
```

`--source` records a reference. With a revision, `--retain FILE` stores the bytes.
`--run LABEL` tags a session.

`simplex note --help` lists reply and retry options. `simplex skill maintainer`
includes setup and publication.

## Maintainer

- `simplex backend add --help` covers PostgreSQL profiles. `simplex migrate`
  applies schema changes to the selected store.
  `simplex project create NAME` creates a project.
- For Entra, use `simplex backend add NAME --postgres ENDPOINT --entra` with a
  password-free URI and an existing Azure CLI sign-in. Check the account and
  confirm the project UUID before writing. Never paste a token or switch
  identities to work around a failure.
- `simplex preview change.json` returns the proposed claim, inputs and digest.
  `simplex publish change.json --digest DIGEST` commits that preview.
  `simplex history` shows revisions and their grounds.

See `docs/cli.md` for the change format, backups and upgrades.
