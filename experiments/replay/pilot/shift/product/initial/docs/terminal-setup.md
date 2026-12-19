# Terminal setup

North Terminal sets the floor order to standard, rush, then oversize. The terminal layout is carried in the digest configuration. Scanner exports only carry lanes that recorded scans during the shift. At the pilot terminal, oversize can go several shifts between scans.

The export records cartons as a nonnegative integer and scan time in UTC. A scan can contribute zero cartons when the operator checks an empty pallet tag. Treat scanner exports without data records as an upstream intake error.

Keep the TSV header enabled in scanner settings. Ops can replay a file to a scratch output directory when a shift has to be rebuilt.
