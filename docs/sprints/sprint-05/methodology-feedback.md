# Methodology feedback — sprint 5

Written during the sprint, not at compound time. Each item is a defect in the tooling or the methodology, not in
this project's code.

## D1 — `dashboard.py` counted none of the findings from sprints 1–4, then double-counted sprint 5

**Symptom, reported by the user:** `docs/dashboard.html` did not reflect the review findings.

**Root cause.** `count_review_findings()` in `.opencode/tools/dashboard.py` matched one format only:

```python
re.findall(rf'RVW-\d+\s*[\[\(]\s*{sev}\s*[\]\)]', content)   # RVW-053 [HIGH]
```

Every review written in this project uses `### RVW-053 — title` with the severity in the enclosing
`## HIGH` / `## MEDIUM` / `## LOW` section and optionally on the next line as `- **severity:** HIGH`.
Neither form matches. Consequences, all measured:

- **sprints 1–4: zero findings counted.** The board reported an empty Quality card for four sprints.
- **sprint 5: double-counted.** A recap line `**RVW-073 (CRITICAL)**` matches, so 28 findings read as 32.
- **`AI-INTEGRITY` counted mentions, not findings** — `len(re.findall(r'\[AI-INTEGRITY\]', content))` — 15
  instead of 5.

**Second defect, found while fixing it.** The health reader chained lookups with `or`:

```python
val = status.get(f"health.dimensions.{dim}") or status.get(f"health.{dim}") or status.get(dim)
```

`0.0` is falsy, so a dimension scoring exactly zero (a floored `review_findings`, an exhausted budget) silently
disappeared from the radar — the worst possible value was the one the chart could not draw.

**Fix (local, `.opencode/tools/dashboard.py`).** Severity resolved in three steps (inline bracket → `severity:`
field → enclosing `## SEVERITY` section), one entry per unique `RVW-` id (recaps cannot inflate), `AI-INTEGRITY`
counted per finding, the `or` chain replaced by `is not None` lookups, and an `open: N` badge added from
`status.yaml → review_findings_open` so "raised" and "still open" are two numbers instead of one.

**Verified:** 95 findings across four sprints (`18 HIGH + 61 MEDIUM + 15 LOW + 1 CRITICAL`), matching the
`### RVW-` heading count of each file. Two files disagree with their own prose — `sprint-02` says 21 under 26
headings, `sprint-03` says 20 under 21 — which is the defect `RVW-052` named in sprint 3 and did not fix.

**Why the user's hypothesis was partly right.** The project ran Lightweight until sprint 2 and Full after. The
format drift is real but it is not the cause: no sprint, in either mode, ever used the bracketed form the parser
required. The parser was written against a format the reviewer templates do not emit.
