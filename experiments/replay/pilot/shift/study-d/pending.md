# RT-39 North Terminal controller rollout

2026-01-07 · Proposed for North Terminal · Pending Operations review

We propose having the controller own the slot layout. The floor lead wants it to distinguish a scanned empty pallet from a lane the shift has yet to scan. Keep every slot on screen. The proposed controller shows “awaiting scan” when there is no CSV record and displays a numeric value when there is one, including zero.

With this controller release, the proposed feed would contain one row for each lane with a scan in floor order. Spare lanes would have no record. The dispatch and scheduler interfaces would carry forward. The incoming reader is available for review. This has no effective date. No change to staging has been authorized.
