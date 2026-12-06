---
name: black-background-figures
description: Adapt scientific figures for black-background slides while preserving data and meaningful colors. Use unchanged source data or coordinates for rerendering, or deterministic pixel rules for publication images, including mixed panels and near-white fringes. Retain measured-intensity images when theme conversion would alter interpretation.
---

# Black-background scientific figures

Aim for readable scientific content on the intended slide, with preserved identities and evidence. A thin residual fringe is acceptable when it does not obscure a label, bond, arrow or category. Do not optimize for a perfectly black silhouette at the expense of content.

## Inspect and choose

Inspect the supplied image before running a conversion. Determine whether it is an original, a source render or an already adapted result. Treat user-approved results as quality references; do not invert them again or infer an original from them. For further conversion, use the retained original. Ask for it only if the requested change depends on missing source information.

Choose by provenance and the roles within each panel, not by file extension:

| Available asset / visible content | Preferred route |
| --- | --- |
| Plot data, plotting source, molecular coordinates or editable artwork | Restyle or rerender from the same data/coordinates; preserve observations, units, uncertainty, identity and legend meaning. Keep the original. |
| Flat line art on a light background | Exact-neutral pixel inversion, with colored label boxes protected where needed. |
| Text mixed with shaded structures, near-white backgrounds or enclosed white spaces | Region-aware rules after visual inspection; see [regions](references/regions.md). |
| Gels, microscopy, fluorescence, density or continuous measured color scales | Keep the original on a light panel; protect measured subpanels in mixed figures. |
| Already usable dark image | Keep it. Evaluate it at its intended display size before proposing changes. |

For a published image, preserve the original crop and aspect ratio. Do not trace curves, reconstruct structures, erase bands, denoise, sharpen, interpolate observations or use generative image editing. A PNG export from another format is a separate documented preprocessing step; it cannot recover detail lost in a screenshot.

## Apply the smallest sufficient change

**Simple line art:**

```bash
python scripts/pixel_theme.py original.png dark.png --kind line-art --mode neutral-invert
python scripts/verify_theme.py dark.json --source original.png
```

The default selects exactly achromatic pixels. Their RGB channels become `255 - channel`; colored pixels and alpha stay unchanged. It preserves dimensions and pixel locations, not necessarily perceived contrast. Use repeated `--protect x,y,w,h` for colored labels with readable black or white text. Do not blindly invert all text: assess each label against its own background.

**Mixed figures:** read [region configuration](references/regions.md). Initialize a source-bound config with `python scripts/region_theme.py init original.png regions.json`, then define actual region roles. The generated config keeps everything unchanged until edited. Use neutral inversion for text on a plain background, bright-only inversion for reviewed blank spaces, and exterior-connected inversion for background around shaded objects. Protect colored labels, highlights and measured regions as appropriate. Connectivity is a heuristic, not object recognition.

Start at tolerance 0. Increase tolerance only within a visually identified region when near-neutral background is demonstrably missed. Inspect what the added mask selects; neither tolerance 20 nor minimum channel 220 is a universal preset. Use the original for every candidate. Never chain conversions to remove remnants.

For common failures, candidate comparison and stopping criteria, read [visual decisions](references/visual-decisions.md). Avoid generating a large parameter grid. Prefer one conservative baseline and one targeted revision when there is a visible defect to resolve.

Keep existing categorical colors and their legends. If a color is unreadable on black, prefer rerendering when possible or explicit, jointly documented category/legend remapping; `--color-map` supports exact RGB pairs only. Do not remap measured colormaps or shaded structures as if they were flat categories. See [palette guidance](references/palette.md) only when choosing colors.

## Verify and finish

Run the appropriate saved-file verifier. Then inspect the original/adapted pair at the intended display size and check relevant edges at full resolution or magnified: labels, minus signs, arrows, thin bonds, error bars, dark structures, colors and legends. Review both masks for the region route; its review mask is not a complete ambiguity detector.

Accept a variant when its scientific content and labels remain readable and no meaning-bearing feature is lost. Record minor residual fringes if acceptable; stop when removing them would require guessing or weaken a real feature. If uncertain, keep a light panel. A pixel-check pass is separate from visual review and user approval.

Deliver the selected image and a short statement of method, verification, remaining visible limitations and review status. Keep the attributable original, source hashes, parameters/config, masks and comparison beside the asset. Existing files are not overwritten. Do not call a result user-approved without actual approval. Follow the current project's slide language, fonts and sizes; this reusable skill imposes no project-specific typography or molecular palette.
