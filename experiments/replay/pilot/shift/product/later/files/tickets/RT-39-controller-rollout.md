# RT-39 North Terminal controller rollout

2026-01-07 · Accepted by North Terminal Operations · Controller live in staging

The controller now owns the slot layout. The floor lead uses it to distinguish a scanned empty pallet from a lane the shift has yet to scan. Keep every slot on screen. The controller shows “awaiting scan” when there is no CSV record and displays the numeric value when there is one, including zero.

Effective with this controller release, the feed must contain one row for each lane with a scan in floor order. Spare lanes have no record. This replaces the CSV layout acceptance in RT-18 for North Terminal. The controller reads the existing path and columns, and the dispatch and scheduler interfaces carry forward.

The rollout changed the wall reader and this acceptance record. The digest writer is still part of the pending dependency-upgrade work. Apply the current feed acceptance before deploying the combined release.
