# Simplex

`simplex backend list` shows local profiles. `simplex --backend NAME project show PROJECT`
resolves a project name or UUID. Set `SIMPLEX_BACKEND` and `SIMPLEX_PROJECT`
for the examples below, or pass `--backend NAME --project UUID` on each call.

## Read

- `simplex view` shows reviewed claims, outstanding challenges and recent threads.
  `simplex view --at PIN` replays a saved view pin.
- `simplex find TEXT` searches reviewed claims. `simplex trace CLAIM --at PIN`
  follows links in both directions using the pin from the search.
- `simplex inbox --after THROUGH` lists arrivals since an event cutoff.
  `simplex view RECEIPT` shows the thread and later responses.

## Contribute

```sh
simplex note "The run used the previous build."
simplex note "The recorded digest matches the new build." --challenges RECEIPT --source run.log --revision build-9
```

`--source` records a reference. With a revision, `--retain FILE` stores the bytes.
`--run LABEL` tags a session. Actor and reviewer fields identify accounts
that agents and people can share.

`simplex note --help` lists reply and retry options. `simplex skill maintainer`
includes setup and publication.

## Maintainer

- `simplex backend add --help` covers PostgreSQL profiles. `simplex migrate`
  applies schema changes to the selected store.
  `simplex project create NAME` creates a project.
- `simplex preview change.json` returns the proposed claim, inputs and digest.
  `simplex publish change.json --digest DIGEST` commits that preview.
  `simplex history` shows revisions and their grounds.

See `docs/cli.md` for the change format, backups and upgrades.
