# Progress

## Audience motivation — 2026-12-06

Updated the opening paragraph in all three README languages to explain the practical motivation: accommodating viewers who find large, bright white areas uncomfortable while preserving scientific information. Kept it brief, with no disease-specific or universal accessibility claims. Next: gather feedback on the existing workflow and examples.

## README languages — 2026-12-06

Added Simplified and Traditional Chinese README pages with top-of-page links between all three languages. English remains the repository default. Translated the workflow diagram; the four original comparison boards are shared. CLI commands, source attribution and limits remain equivalent. Processing scripts and SKILL.md are unchanged.

## 0.3.0 publication update — 2026-12-05

The maintainer approved merging PR #1 and updating the installed skill. Rewrote the README in plain language, added a workflow diagram, and shortened the skill entrypoint. Moved CLI detail into a linked reference; preserved the scientific-content constraints and added two lessons from the showcase (tinted text and protection around circular symbols). The four examples stay visible in the README. Processing code is unchanged. Merge and installation receipts are checked separately; older entries below describe their status at the time.

## Showcase update — 2026-12-05

Prepared four README comparison boards: synthetic source plots, colored schematics, protected heatmaps, and attributed real molecular-structure excerpts. The user authorized displaying all four examples. The gallery identifies each method, preserves the distinction between pixel verification and source rerendering, and records residual artifacts. No conversion code changed. Local links and image files checked; remote publication is verified separately in the project receipt.

## 0.3.0 candidate — 2026-12-05

Prepared region-aware processing for the public package. Added a safe `init` command that binds a keep-only config to the actual source, clearer routing by panel roles, explicit protection of readable colored labels, and visual acceptance with tolerable residual fringes. Removed project-specific typography and molecular palette requirements from the reusable instructions. The legacy pixel helper is unchanged.

Validation: all 38 tests passed (20 legacy, 18 region tests); skill metadata validation passed in an isolated PyYAML environment; the init/apply/verify CLI round trip passed. The synthetic region example passed all 17 replay checks. Its comparison, selection mask and review mask were inspected: colored areas, the enclosed white highlight and black text on the yellow label remain visible. Black outlines blend into the dark background in this fixture, illustrating why each real figure still needs visual review. No broad real-image benchmark or independent user acceptance is claimed.

Publication: uploaded to `improve-region-workflow` for review. The uploaded source tree was fetched and matched the tested local candidate byte-for-byte. The default branch and installed skill have not been replaced; no tagged release was created. The subsequent showcase update includes explicitly requested, attributed third-party figure excerpts. Next: review the candidate, then gather varied real-image feedback before adding new transformation algorithms.

2026-12-01: Added 0.3.0-local region-aware apply/verify tool, source-bound JSON configs, rectangle unions, explicit overlap/protection priority, four-connected background selection with optional manual seeds, selection/review masks, documentation and a synthetic example generator. All 35 tests passed (20 legacy + 15 region-specific). Real source replay matched the user-favored trial exactly; original scientific assets remain outside this package. Installed the new files into the local skill without modifying its legacy helper. No slides changed and no upload or GitHub mutation performed. Next: apply to individual images only within the user's requested scope and review remaining thin fringes; no publication planned without authorization.

## 0.2.0 review release — 2026-11-23

Prepared the 0.2.0 source package for the public repository [LinfengHarryHu/black-background-figures](https://github.com/LinfengHarryHu/black-background-figures), containing the skill, CLI, verifier, palette guidance, disclosure language, synthetic example and tests. This package does not replace an existing live installation. A source publication is distinct from a tagged release.

Completed:

- Explicit 8-bit PNG input checks and non-overwriting output/audit files.
- Deterministic neutral inversion and exact categorical remapping, with protected regions, unchanged alpha and rejection of observed color collisions.
- Byte-identical keep mode for measurement images.
- Saved-file verification of hashes, per-pixel replay, masks, dimensions and supported color metadata. Neutral inversion is also checked by inverse recovery.
- Twenty local tests passed, including explicit expected pixels, optimized-Python execution, output/mask tampering, protected regions, unsupported inputs and all output-file collisions. See [validation report](tests/validation_report.json).
- The synthetic example was compared visually at full size: labels, minus sign, arrowhead, error bars and category colors remain readable. Its verifier passed all checks. This is an illustrative fixture, not a validation of experimental images or of a slide deck.
- Skill metadata validation passed. No third-party paper figures or personal project paths are included in the public package.

The verifier shares the versioned transformation code; the tests include explicit expected values, but there has been no independent external code review. Reproducible pixel changes do not guarantee equal perceptual visibility or authenticate the supplied original. The supported scope is presentation PNGs, not raw quantitative image processing.

## Next

1. Select a license; no separate open-source license has been granted.
2. Collect feedback on the public source package before deciding whether to publish a tagged release.
3. Collect independent review and examples before expanding supported image formats or transformations. Review each real figure separately; existing slide assets are not retroactively verified by this release.
