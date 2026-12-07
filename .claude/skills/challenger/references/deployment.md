# Challenge a deployment

Inspect the proposed sequence and environment constraints without changing live state. Distinguish documented recovery procedures from tested ones.

- Trace old and new versions coexisting, including readers, writers, queued messages, configuration and data formats.
- Simulate a partial rollout, lost dependency or interrupted migration. Check retry safety, capacity and blast radius.
- Identify an observable success signal, failure threshold, decision owner and stop action. Do not invent service objectives or assume dashboards exist.
- Trace recovery after the first irreversible step. Check whether rollback restores data compatibility or requires a forward fix. Request a rehearsal when evidence is missing.

Example: restoring an older binary may leave newly encoded records unreadable. Verify backward compatibility with a representative record before declaring rollback viable.
