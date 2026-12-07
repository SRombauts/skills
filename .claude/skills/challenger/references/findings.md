# Adjudicate review findings

Assess the underlying artifact and the supplied claims separately. The overall assessment concerns the artifact within the reviewed scope. A severe accusation that is refuted does not block the artifact.

1. Preserve each original ID, or assign one if absent. Split compound claims when the parts have different outcomes. Compare the reported revision with the current one.
2. Derive expected behavior from the contract and trace the claimed trigger independently. Check the strongest reason the author might be right and the strongest reason the reviewer might be right.
3. Return one verdict per claim, even for rejected claims. Explain the decisive evidence, original and reassessed impact, and what would resolve any uncertainty.

| Verdict | Use when |
| --- | --- |
| CONFIRMED | The trigger is reachable and the claimed violation follows. |
| REFUTED | Evidence contradicts a necessary premise or consequence. |
| PARTIALLY_CONFIRMED | Only part of the factual claim holds. Specify which part. |
| INCONCLUSIVE | Evidence cannot resolve the claim. Identify the missing check. |
| ACCEPTED_TRADEOFF | The effect is real and explicitly accepted by an authorized decision within applicable constraints. Cite that decision. |

Regrade severity independently. A confirmed defect with exaggerated severity remains CONFIRMED. Do not infer acceptance from silence or dismiss an issue because reproduction failed once.

Carry unresolved blockers forward on the same revision. On a changed revision distinguish historical validity from current status. Mark a fix verified only after checking the original trigger against the change. Missing history or an empty later review cannot establish resolution.

Example: a review claims a null dereference. Trace all reachable entry points, including construction and mutation. A proven non-null invariant refutes the claim. One guarded caller with other callers unseen leaves it inconclusive.
