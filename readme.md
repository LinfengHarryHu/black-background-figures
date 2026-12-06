# Black Background Figures

**English** · [中文（简体）](README.zh-Hans.md) · [中文（繁體）](README.zh-Hant.md)

**Make scientific figures fit black-background slides. Keep the data and meaningful colors.**

This skill grew from a practical need: accommodating viewers who find large, bright white areas uncomfortable. It adapts scientific figures for dark slides while preserving meaningful colors, labels and data, so presenters can respond to their audience's needs without losing scientific information.

It chooses a suitable method, runs color-processing scripts, and checks the result. **It does not use AI to redraw the figure.**

![How the skill adapts a figure: choose a method, change the presentation, check the result](examples/workflow.svg)

## See the results

Four worked examples. Click any image to enlarge it. Complex pictures need their regions checked and configured; this is not a one-click filter for every image.

### Color-coded schematics

Keep the colored symbols and their letters. Change the background and connecting lines. Synthetic example.

[![Original and adapted color-coded schematic](examples/showcase/02_schematic_comparison.png)](examples/showcase/02_schematic_comparison.png)

### Real molecular structures

Left: original. Middle: one rule across the image. Right: separate rules with the labels protected. Both use tolerance 20. The white label text survives; some fine rims remain.

[![Original, global baseline and region-aware molecular structure crops](examples/showcase/03_structures_comparison.png)](examples/showcase/03_structures_comparison.png)

Source: Yoon et al., *Science* (2026), Fig. 1F, [doi:10.1126/science.aei3472](https://doi.org/10.1126/science.aei3472). Third-party figure excerpts; their original rights still apply.

### Plots from your own data

Have the plotting code? Render the same curves and error bars with a dark style. Synthetic data, rendered from source.

[![Same synthetic curves rendered on light and dark backgrounds](examples/showcase/01_curves_comparison.png)](examples/showcase/01_curves_comparison.png)

### Heatmaps with protected measurements

Change the surrounding background and labels. Leave the heatmap and colorbar pixels untouched. Synthetic data.

[![Synthetic heatmap with unchanged data region and colorbar](examples/showcase/04_heatmap_comparison.png)](examples/showcase/04_heatmap_comparison.png)

[Methods and review limits](examples/showcase/readme.md) · [Recorded pixel checks](examples/showcase/verification.json)

## Use it with an AI assistant

Copy this repository into your assistant's skills folder as `black-background-figures` (without `.git`). Install the Python dependencies below. Then attach an original figure and ask:

> Use black-background-figures to adapt this figure for a black slide. Keep the category colors and readable labels. Show me the before/after comparison.

The assistant follows [SKILL.md](SKILL.md). Already have a good dark version? Keep it. Small harmless fringes are fine; readable content matters more than a perfectly clean edge.

## Run the scripts yourself

Python 3.9+, NumPy and Pillow. The processing scripts run locally, without a model or API key.

```bash
python -m pip install -r requirements.txt
python scripts/pixel_theme.py examples/synthetic_original.png dark.png --kind line-art
python scripts/verify_theme.py dark.json --source examples/synthetic_original.png
```

For mixed figures, create a region config, inspect the image, and edit the config before applying it:

```bash
python scripts/region_theme.py init original.png regions.json
python scripts/region_theme.py apply original.png dark.png --config regions.json
python scripts/region_theme.py verify dark.json --source original.png
```

The starter config changes nothing until you edit it. See [region settings](references/regions.md) and [CLI details](references/cli.md).

## What you get

An adapted image, a before/after comparison, masks showing the selected pixels, and a record of the settings. The verifier checks that the saved image matches those settings. **You still need to look at the result:** a correct color change can make a faint bond or label harder to see.

Keep intensity images such as gels and microscopy on their original background. Protect quantitative color scales in mixed figures. If a dark version loses useful detail, use the original on a light panel.

[Checks and disclosure](references/verification.md) · [Troubleshooting](references/visual-decisions.md) · [Development record](progress.md)

Version **0.3.0**. A software license has not yet been selected. Third-party figures retain their original rights.
