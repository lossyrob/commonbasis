# Catalog decision experiment

Hypothetical preview, one instant, one catalog image shared by A and B. All runs and identifiers are synthetic.

Each question stands alone. **Entailed** means every compatible assignment satisfies the goal. **Ruled out** means none do. **Open** means examples of both survive. **Conflict** means the premises themselves cannot coexist. Examples are logical possibilities, never additional observations.

## Can a shared principal reach both servers under a global limit?

Design · **ruled out** · Goal `admit_A and admit_B`

Premises used — `binding_rule`, `one_principal`, `single_binding`

Counterexample — `admit_A=no, admit_B=yes, global_limit=yes, shared=yes`

## What changes if registration uniqueness is local to each server?

Design · **open** · Goal `admit_A and admit_B`

Premises used — `binding_rule`, `one_principal`, `local_binding`

Counterexample — `admit_A=no, admit_B=yes, global_limit=no, shared=yes`

Passing example — `admit_A=yes, admit_B=yes, global_limit=no, shared=yes`

## Do two activation promises guarantee approved delivery?

Design · **open** · Goal `serve_A and serve_B and approved`

Premises used — `activate_A`, `activate_B`

Counterexample — `approved=no, serve_A=yes, serve_B=yes`

Passing example — `approved=yes, serve_A=yes, serve_B=yes`

## What if the design also guarantees the approved digest?

Design · **entailed** · Goal `serve_A and serve_B and approved`

Premises used — `activate_A`, `activate_B`, `pin_digest`

Passing example — `approved=yes, serve_A=yes, serve_B=yes`

## Does the sibling failure settle the installer question?

Evidence at installer · **open** · Goal `token`

Premises used — none

Excluded `api_rejection` — workload = api vs installer.

Counterexample — `token=no`

Passing example — `token=yes`

Verify the installer’s own credential path in the target context. Yes → entailed. No → ruled out.

## What does the current bundle evidence establish?

Evidence at preview · **open** · Goal `serve_A and serve_B and approved`

Premises used — `run_A`, `manifest`

Excluded `older_B` — build = r6 vs r7.

Counterexample — `approved=yes, serve_A=yes, serve_B=no`

Passing example — `approved=yes, serve_A=yes, serve_B=yes`

Repeat the same check on A. No split among the remaining possibilities.

Check activation on B using r7. Yes → entailed. No → ruled out.

## If B passed on this build, could we close the pair?

Evidence at preview · **entailed** · Goal `serve_A and serve_B and approved`

Premises used — `run_A`, `manifest`, `run_B`

Passing example — `approved=yes, serve_A=yes, serve_B=yes`

## Would that cover every enabled preview server?

Evidence at preview · **open** · Goal `serve_A and serve_B and approved and (not extra or rest_ok)`

Premises used — `empty_remainder`, `run_A`, `manifest`, `run_B`

Passing example — `approved=yes, extra=yes, rest_ok=yes, serve_A=yes, serve_B=yes`

Counterexample — `approved=yes, extra=yes, rest_ok=no, serve_A=yes, serve_B=yes`

Reconcile the enabled fleet against A and B at s1. Yes → entailed. No → open.

## What if the inventory also establishes the population?

Evidence at preview · **entailed** · Goal `serve_A and serve_B and approved and (not extra or rest_ok)`

Premises used — `empty_remainder`, `run_A`, `manifest`, `run_B`, `inventory`

Passing example — `approved=yes, extra=no, rest_ok=yes, serve_A=yes, serve_B=yes`
