# Research review (same-agent, disclosed)

No independent-model review was obtained for P073 (Codex quota frozen;
free-model route not used for review). This is the author's own
adversarial pass, 2026-12-24. Weight accordingly.

## Strongest objections and responses

1. "Ambiguous classifier + resolving expression is not silent risk."
   Partly right: 21/161 silent-risk packages have an expression; manual
   labelling marked 5/40 incorrect for exactly this redundancy. Primary
   metric kept as preregistered; strict sensitivity excluding
   expression-resolved redundant classifier flags is 140/550 (25.5%),
   reported in abstract. The phenomenon survives the stricter definition.
2. "pip-licenses is a reporter, not a compliance gate; strawman?"
   It is the default single-answer source SBOM workflows copy; baseline
   reimplementation verified 9/9 against real pip-licenses 6.0.2
   --from=mixed including its PEP-639 suppression. We measure what that
   workflow passes silently, not that pip-licenses is buggy.
3. "ScanCode/ClearlyDefined already do this better." At file level and
   as a curated service, yes. lic-triad's niche is pre-install,
   registry-cost, declared-source consistency with PEP 639 ambiguity
   semantics; no detector-superiority claim. A head-to-head against
   ScanCode on the same 550 was not run (unverified, listed in BRIEF).
4. "Download-ranked frame is CI/bot-weighted." True; claims scoped to
   the frame, tier-stratified, frame-weighted rate given. Long tail
   beyond rank 15,000 unmeasured and likely worse (tier gradient
   15.0% -> 35.3% suggests so, but that extrapolation is not claimed).
5. "Fingerprint rules are crude." Abstention by design:
   FILE_UNRECOGNISED 29/550 (5.3%); FILE_EXTRA 6.7% often vendored
   licences, excluded from silent-risk. Bundled-file findings are
   secondary; primary metric uses declared sources only.
6. "Expression set semantics miss AND/OR disagreement." Conservative
   direction (undercounts conflict); CONFLICT is only 3/550 and one
   example (LicenseRef-NVIDIA vs LicenseRef-Proprietary) is arguably a
   false positive. The headline rests on ambiguity, not conflict.
7. "Single annotator precision." Disclosed; rubric frozen before
   labelling, borderline counted incorrect, justifications shipped.
   35/40 (87.5%) clears the preregistered 0.7 gate, but a second
   annotator could move it.

## What would change the conclusion

If most ambiguous-classifier packages also carried a resolving
expression, silent-risk would collapse to the strict rate — it does not
(25.5% strict vs 29.3% primary). If pip-licenses flagged ambiguity, the
asymmetry would vanish — v6.0.2 does not.
