# RT-23 Limit dispatch summary to lanes with scans

2025-09-05 · Done

Dispatch uses the active list to fan out a handshake to each lane with a recorded scan. Return a lane once with its scan count even when an operator scanned an empty pallet. Spare lanes need no handshake. Retain floor order to keep the handover predictable.

The total carton count stays independent. It goes to the terminal trend chart once per shift.
