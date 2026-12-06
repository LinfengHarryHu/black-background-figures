# Showcase methods and provenance

These four boards are reviewed examples for the 0.3.0 candidate. They are display layouts: the raw raster conversions preserve source dimensions, while copies within boards are resized for comparison.

- Curves: original synthetic data, rendered twice from identical data, axis limits, colors, markers and errors. Pixel replay does not audit source-code rendering.
- Schematic: original synthetic raster; neutral inversion with tolerance 24, protecting the inner lettering of colored circles. Pixels with chroma above 24 were checked unchanged.
- Structures: Yoon et al., Science (2026), Fig. 1F, DOI 10.1126/science.aei3472. Both the global baseline and region version use tolerance 20. Region protection preserves the original label boxes. These are third-party excerpts; no ownership or reuse license is granted for their underlying artwork.
- Heatmap: original synthetic raster; neutral inversion with tolerance 24 outside protected matrix/colorbar rectangles. Those rectangles were checked pixel-identical.

All four raster conversions passed 17 saved-file replay checks. The agent inspected the four boards, originals and relevant masks; user authorization to display examples is not an independent scientific validation. Thin rims and speckled shading in the real structures remain. The records in verification.json concern these specific generated files, not arbitrary figures or later variants. Audit sidecars and raw sources were retained in the preparation project; this gallery ships boards and a summary, not a complete rerunnable archive. Runnable synthetic fixtures are provided one directory above.

The first trial exposed two configuration pitfalls: exact-neutral selection missed slightly tinted dark text, and rectangular protection around entire circular symbols retained white corners. Revised configurations broadened the neutral tolerance and limited protection to inner lettering. These results required inspection and manual region selection; there is no automatic semantic segmentation claim.
