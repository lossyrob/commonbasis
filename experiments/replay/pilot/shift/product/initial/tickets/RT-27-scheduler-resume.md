# RT-27 Scheduler resume watermark

2025-10-08 · Done

Write the most recent scan time as a Unix epoch count in nanoseconds in `run-info.json`. The job runner persists this value between digests. It compares the integer to the next input watermark before scheduling a replay.

Use the maximum timestamp from the file. The scanner can append records from a delayed upload after newer scans.
