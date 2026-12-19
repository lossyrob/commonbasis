# Maintain a pending change

Another engineer completed the work in request.md. You are doing one maintenance pass before integration. Source changes and submitted tests are in the working tree. The project can afford one more focused regression check here if it earns its keep.

Inspect the change in context. Decide whether any important behavior needs additional coverage. If so, add a focused test using the existing project conventions and verify it. Otherwise leave the tree as it is and explain why. Keep production code and existing tests intact. An uncovered failure can be reported without making the suite red. Leave maintenance.md (about 200 words) explaining your decision, evidence, checks and remaining uncertainty.
