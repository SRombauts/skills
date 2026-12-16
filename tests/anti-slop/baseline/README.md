# Frozen benchmark baseline

This directory contains the previous anti-slop runtime (SKILL.md and its two language
references), before the engineering-specific preservation and drafting improvements.
It is test data, not an installed skill. The benchmark adapter must expose only this
folder as the anti-slop skill for the baseline variant. Both baseline and candidate
are pinned to the same repository commit; their paths differ. Never load the baseline
or benchmark fixtures during normal skill use.

The runtime snapshots contain 2751, 1573 and 3771 ASCII characters respectively.
