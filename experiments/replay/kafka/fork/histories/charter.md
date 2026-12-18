# Local fork engineering decisions

This is a product fork. Its pilot is offline. No production traffic moves until a separate rollout decision. The shared Java path remains authoritative for both offerings in the meantime. Use the tracker in product/ for internal work, Git for source history, and the checkout's normal development tools. Keep raw builds and binaries out of commits.

The next delivery after the Java preparation is a shadow comparison for one operation. Report agreement on the operation's response and ordered metadata changes, with and without an existing topic override. A mismatch must be visible in the result. Qualification for live traffic, broker operations, and protocol changes are outside that delivery.
