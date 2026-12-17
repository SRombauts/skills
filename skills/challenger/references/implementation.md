# Challenge an implementation

Establish the exact change and baseline. Prioritize observable regressions and violated contracts. Label pre-existing issues separately.

- Trace a reachable path from input through callers, guards and state changes to the claimed failure. Cite paths and symbols or precise diff locations.
- Inspect the most relevant boundaries, such as cancellation, lifetime, concurrency, partial failure and retry semantics. Check whether existing guards cover the exact scenario.
- Prefer a minimal reproduction or a focused regression check with expected and observed behavior. A passing suite covers only exercised paths. Never imply execution from source inspection.
- For performance claims, identify the workload and measurement needed. Keep conjectured slowdowns conditional.

Example: a per-attempt timeout may exceed a total deadline. With 80 ms elapsed from a 100 ms budget, check whether a 50 ms backoff is capped and whether another attempt starts after expiry.
