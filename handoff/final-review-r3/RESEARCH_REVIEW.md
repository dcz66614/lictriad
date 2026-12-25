# Research review (same-agent, disclosed; R2 updated 2026-12-24)

No independent-model review was obtained for P073 (Codex quota frozen;
free-model route not used for review). This is the author's own
adversarial pass, updated after the R1 revise round. Weight
accordingly. The R1 external review was right on the central point:
the original headline was inflated and the precision labels were a
rubber stamp. This file records what changed and what remains weak.

## What R1 forced us to concede

1. Headline inflation. 161/550 (29.3%) counted coarse classifiers
   already resolved by a precise legacy-SPDX or expression value in
   the baseline output itself (requests: legacy Apache-2.0 beside
   Apache Software License classifier). Truly-unresolved is
   76/550 (13.8%, frame-weighted 16.9%). Strict sensitivity
   140/550 = 25.5% (R2 fixed a double-rounding error).
2. Precision rubber stamp, twice. Original 35/40 was boilerplate;
   R1 '20/40 re-review' was script relabeling (programmatic
   reconciliation, renamed R2). Manual audit R2 of a random 40 of
   the 76 truly-unresolved: 32/40 CORRECT, 8 over-flags all
   full-text/version-explicit legacy fields. Single annotator.
3. Licence-file false positives. 22 of 59 NO_LICENSE_FILE flags were
   fetcher bugs (central directory larger than the 64 kB tail), not
   missing files and not the 300 kB cap (0 cases). True rate
   37/550 at R1; 16 packages have no wheel. R2 re-ran the fixed
   fetcher on all 534 wheels; bandwidth 1.20% was buggy-fetcher
   output and is superseded by the full-refetch figure.
4. Conflict mapping bug. Generic Other/Proprietary vs
   LicenseRef-NVIDIA-Proprietary is one family; CONFLICT 3 -> 2.
5. Provenance. fetch_meta sample_n=538 was a counting bug; snapshot
   is the preregistered 550 (full census + 3x150).
6. Baseline branch bug. Expression exactly "UNKNOWN" suppressed the
   legacy field in our reimplementation; the real tool includes it.
   All-branch fixture now 26/26 against real pip-licenses 6.0.2.
7. Prior art understated. licenseal already does registry-side
   pre-install checking across ecosystems; remotezip already does
   Range zip access; MSR 2024 already mined licence metadata at
   scale (pre-PEP-639); the 2025 Discourse thread is discussion,
   not a study. Unverified citations deleted.

## Remaining strongest objections

1. "13.8% is packaging." The original flag was indeed half noise
   (20/40 reconciliation); the truly-unresolved subset excludes
   exactly that noise, manual audit judges 32/40 of it correct,
   and its rate
   rises with rank (4.0% top-100 to 17.3% at 5001-15000). Whether
   that measurement plus triage workflow clears the bar is the
   reviewer's call; we no longer claim a gate.
2. "pip-licenses is a reporter, not a compliance gate; strawman?"
   It is the default single-answer source SBOM workflows copy;
   baseline verified branch-by-branch. We measure what that
   workflow passes silently, not that pip-licenses is buggy.
3. "ScanCode/ClearlyDefined/licenseal already do this better." At
   file level, as a curated service, and for compatibility
   verdicts, yes. No head-to-head on the same 550 was run
   (unverified, listed in BRIEF).
4. "Download-ranked frame is CI/bot-weighted." True; claims scoped
   to the frame, tier-stratified, frame-weighted rate given. Long
   tail beyond rank 15,000 unmeasured.
5. "Fingerprint rules are crude." Abstention by design:
   FILE_UNRECOGNISED 30/550 (5.5%); FILE_EXTRA 45/550 (8.2%) often
   vendored licences, excluded from headline.
6. "Expression set semantics miss AND/OR disagreement." Conservative
   direction; CONFLICT is only 2/550. Headline rests on ambiguity.
7. "Single annotator precision." Still true for the R2 manual
   audit (agent annotator, no inter-rater check); a second
   annotator could move 32/40 either way.

## What would change the conclusion

If a head-to-head showed licenseal or ClearlyDefined already flags
the same truly-unresolved 76 at registry cost, the tool increment
collapses to the measurement alone. If pip-licenses flagged
ambiguity, the asymmetry would vanish — v6.0.2 does not.
