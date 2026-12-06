---
name: black-background-figures
description: Adapt scientific plots, diagrams and paper figures for black-background slides. Restyle from source data or use pixel color rules; preserve meaningful colors and protect measured image regions.
---

# Black-background figures

Make the figure readable on a black slide. Preserve the scientific content and meaningful colors; a small harmless fringe is acceptable.

## Choose a method

Inspect the image first. Use the retained original for each attempt. An already adapted image can be a quality reference; do not invert it again or infer the original from it.

| What you have | What to do |
| --- | --- |
| Plotting code, data, coordinates or editable artwork | Restyle from the same source. Preserve values, units, uncertainty, identities and legend meanings. Keep source records; the pixel verifier does not check this route. |
| Simple light-background line art | Use neutral inversion; protect readable text inside colored labels. |
| Mixed text, shaded structures or near-white background | Use separate region rules. Read [regions](references/regions.md). |
| Gels, microscopy, fluorescence or quantitative color scales | Keep the measured pixels unchanged on their original background. Protect these panels when adapting surrounding content. |
| A usable dark figure | Keep it. |

For paper images, change colors only. Do not redraw, reconstruct, denoise, sharpen or use generative editing. Preserve the crop, dimensions and aspect ratio; document any separate export or crop. Keep source attribution.

## Convert

Use an 8-bit PNG presentation copy; retain the publication or raw source. See [CLI details](references/cli.md) for supported inputs and options.

```bash
python scripts/pixel_theme.py original.png dark.png --kind line-art
python scripts/verify_theme.py dark.json --source original.png
```

For mixed figures:

```bash
python scripts/region_theme.py init original.png regions.json
# Inspect the image and edit the keep-only config.
python scripts/region_theme.py apply original.png dark.png --config regions.json
python scripts/region_theme.py verify dark.json --source original.png
```

Start with exact-neutral selection. If it misses near-neutral background or slightly tinted dark text, adjust tolerance only in inspected regions and check the added selections. No threshold works for every image. Exterior connectivity is a background heuristic, not object recognition.

Protect labels against their own backgrounds. For nonrectangular symbols, avoid protecting a bounding rectangle that includes exterior white corners; protect the necessary interior instead. Preserve category colors and their legends. Read [palette guidance](references/palette.md) before explicit remapping; never treat measured gradients or shaded structures as flat categories.

## Check and deliver

Run the saved-file verifier. Compare the original and output at slide size, then inspect suspect edges at full resolution. Check labels, minus signs, arrows, bonds, error bars, colors and shading. Inspect both region masks; the review mask does not flag every ambiguity.

If something is wrong, make a targeted revision from the original. Do not chain conversions or chase every fringe. Stop when further cleanup would weaken a feature or require guessing; use a light panel if needed. See [visual decisions](references/visual-decisions.md).

Deliver the selected image with a short method, check result and any remaining issue. Retain the original, config, masks, comparison and source records. Pixel checks, visual review and user approval are separate; see [verification](references/verification.md). Files are not overwritten. Follow project-specific slide styling rather than imposing a fixed palette or font.
