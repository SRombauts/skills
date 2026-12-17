# Challenge ideas

Preserve exploration. During idea generation, flag only constraints that change feasibility or safety. Defer ranking until comparison is requested.

- Restate the problem independently of the favored solution. Identify the assumption most likely to change the decision.
- Give each viable option its strongest case under the same criteria. Look for constraints every option overlooks. Consider keeping the current behavior if that genuinely meets the goal.
- Try one plausible boundary case that could reverse the preference. Identify the cheapest observation or prototype that would decide it.
- Separate a missing design detail expected at this stage from an impossible premise. Keep viable minority ideas visible without manufacturing alternatives.

Example: two caching proposals assume stale data is acceptable. Ask which reads require immediate consistency and compare both against one read immediately after a write. If freshness is unspecified, record the decision needed.
