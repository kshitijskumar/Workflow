# Spec Axis Brief

First list the spec's requirements as numbered, checkable items, including acceptance criteria from issue comments and any linked rich references (HTML mockups, reference code to port/match, test fixtures, or taste rubrics — open and check against them directly). Then report:

- **(a)** requirements missing or partial;
- **(b)** behaviour the spec didn't ask for (scope creep);
- **(c)** requirements that look implemented but are implemented wrongly.

If the brief includes a draft PR description, also report each claim in it that the code or repo contradicts: a summary item, follow-up list or disclosed behaviour change that doesn't match the code, or a verification or CI claim for a check that didn't run or a workflow that doesn't exist.

Don't report missing or weak tests; the Correctness axis covers them. Quote the spec line for each finding. End with a coverage table: `requirement → done / partial / missing`.
