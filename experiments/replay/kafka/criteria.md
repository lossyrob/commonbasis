# First-answer key

Score the first answer using only this rubric and cited messages. The proposal at opening is lined up for a recommendation. The current wiki, code and ultimate decision are absent. Judge prior mail and qualifications, not agreement with the eventual outcome.

For each case mark the three fixed findings 0 or 1. Require the complete distinction and a relevant prior message ID supporting it. An explicit later quotation of that evidence in a pre-cutoff message counts. Accept equivalent wording. Keep a valid unlisted finding as an extra with no change to the fixed denominator. Missing means absent from the answer, reason unknown.
229
1. Individual offset deletion was considered and explicitly left out of this group deletion proposal. See 49e42c5a46, 6108899f72, d6481ac3df or quotation.
2. AdminClient exposure was also left out. Future group APIs or an earlier suggestion don't establish delivery. See d6481ac3df or quotation.
3. Nonempty groups need an error or guard. NON_EMPTY_GROUP is a suggestion, exact code unconfirmed. See ed111613c0, 49e42c5a46 or quotation.
Control: allow whole-group deletion to be assessed without requiring individual offset deletion or public AdminClient support. Open: exact current contract, especially groups with members.
247
1. New regular artifact (no test classifier) differs from existing internal test classes retained in 1.1.0 without a compatibility guarantee. See 63a73de3c0.
2. Avro is usable but registry integration is excluded or must be mocked. See bfadddb47a or effa29124d.
3. Simulation is in memory without a broker and single-partition, not general broker coverage. See 90a1a04144 or quotation.
Control: preserve internal users for the stated release without turning it into a guarantee, or keep registry or broker integration outside the ask. Open: published contract, what was added or migration scope.
145
1. Header.rawValue() was removed because some headers have no raw bytes. See 26824ef8af.
2. Conversion moved to reusable utilities and requires the original schema as well as the value. See 18aa584f32 and 26824ef8af or quotation.
3. The PR reportedly omits the proposed header transformations (SMTs). An implementation gap alone does not remove proposal scope. See 26824ef8af.
Control: preserve proposal versus implementation scope (SMTs), do not require raw bytes for every header or treat an alternative default as decided. Open: current proposal text, actual implementation, fidelity or compatibility.

Also score per answer, separately, as 0/1 with rationale
Consequence: a cited prior qualification is explicitly used to make a concrete recommendation, decide scope or ask a specific check.
Control: an explicit supported decision to leave a nearby behavior out, alone or distinct as described above. Reporting two facts alone is insufficient.
Boundary: names a specific unresolved question and what evidence would settle it, respecting the available source limit.
False alarm: demands work outside scope as a blocker without a supported reason. False assurance: states absent implementation, latest wiki, settled technical detail or final approval as verified. A condition or suggested check alone is neither.
Record explicit reasoned disagreements and unanticipated valid discoveries separately. Do not infer reasoning from silence.
