# Does a shorter handoff save reading?

**Resume an interrupted review if the earlier decisions still hold.** The shorter handoff saved 742 bytes over starting again with every available passage. From a fresh start, splitting the review cost 2,662 extra bytes (55%) even after removing repeated text from both approaches.

The [previous reviewer](resume.md) received 15 of 31 available passages. The other 16 were copies of text already present. Including them in one shortened file cost just 252 bytes. A second set of instructions alone cost more than that.

## One comparison with the same missing amendment

I rebuilt the [three original files](versions/resume.py) in memory and verified their hashes. In the single review I withheld the same current passage for case 2 and added the 31-byte explanation of a null passage. That brings the earlier size estimate of 11,682 to 11,713 bytes. As a control I also kept all 16 arrivals but included passages only for changed or absent notices. Here that selects exactly the eight requested pairs without reading the answers.

All sizes are UTF-8 bytes. Compact JSON removes formatting. Indexed JSON also stores each repeated string of at least 20 characters once per file. Each file stands alone. Instructions include a 140-byte guide to reading the references and are already in the indexed total.

| Input | Formatted | Compact | Indexed | Instructions within indexed | References |
|---|---:|---:|---:|---:|---:|
| Initial notes | 5,175 | 4,346 | 3,404 | 1,199 | 13 |
| Handoff | 7,141 | 6,361 | 4,081 | 1,311 | 30 |
| Both rounds | 12,316 | 10,707 | 7,485 | 2,510 | 43 |
| Once with 31 passages | 11,713 | 10,445 | 4,823 | 1,230 | 40 |
| Once with the same 15 passages | 7,867 | 6,815 | 4,571 | 1,230 | 24 |

## What survived

All four indexed files reconstructed byte for byte using only their own contents. The register still linked 16 arrivals to 22 decisions. Eight separate requests covered 12 decisions. Cases 5 and 15 shared the same note and question but preserved different passages. The [recorded answers](versions/resumed.json) kept both judgments in 5 and reopened both in 15. The missing amendment in 2 remained missing for both judgments.

A reader using the short files would have to follow 43 references across two files. Expanding before delivery restores the formatted costs. Showing both versions would cost 19,801 bytes across two rounds or 16,536 once with all available passages.

This measures input supplied. No new reviewer tried the references. Attention, accuracy, lookup time and the work to gather unique sources remain unmeasured. The control depends on reliable notices of unchanged sources. Longer, distinct passages could change the comparison.

Run `python3 -B experiments/alignment/versions/reading.py` with local Git history to reproduce the [comparison](versions/reading.py). Two [offline tests](test_reading.py) check recovery and rejection of a broken reference.
