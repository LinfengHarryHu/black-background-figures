# Visual decisions and stopping criteria

Use this guide when choosing a region rule or deciding whether a residual artifact warrants another pass. The goal is stable scientific readability, not minimum bright-pixel count.

## Diagnose before changing a parameter

| Observation | What to check in the original | Targeted action |
| --- | --- | --- |
| Fine white fringe around colored strokes | Is it an original outline or antialiasing against white? Does it obscure content at slide size? | Keep harmless fringes. If demonstrably background, test local bright-only or exterior inversion; compare the changed mask. |
| Speckled white patches on a shaded object | Are they highlights, surface shading or background holes? | Preserve ambiguous highlights. Prefer rerendering from coordinates or keep a light panel. Do not delete speckles based on brightness alone. |
| Black letters in a pink/yellow/orange box become white and less readable | Are the original letters already readable against their colored box? | Protect readable lettering and its colored backing. For circles or other nonrectangular symbols, keep the rectangle inside the symbol so exterior white corners are not protected. White letters may also need protection. |
| Dark bonds, outlines or protein context disappear | Did a bright-only rule leave them dark against the new background? | Consider a separate neutral rule only for a clearly identified line-art region. For ambiguous shaded objects, retain the original panel. |
| Enclosed white spaces remain | Are they blank space inside a schematic, or real highlights? | Use bright-only inversion in confirmed schematic background, or explicit background seeds. Leave unknown enclosed regions alone. |
| Exterior selection does nothing | Does a frame disconnect the panel from the canvas border? | Use an inspected background seed. Seeds replace border seeds, and paths may travel outside the region; inspect the whole mask. |
| Colored line becomes hard to distinguish | Was it already dark, or did a positive tolerance select weak color? | Reduce/localize tolerance. Preserve source colors; use documented categorical remapping only where justified. |
| Slightly tinted dark text stays dark or looks hollow | Is the letter interior near-neutral but outside the exact-neutral mask? | Adjust tolerance within the inspected text region and compare the added selections; do not increase it across the whole figure by default. |
| Fine text is unreadable in the source itself | Is the input a small screenshot or compressed crop? | Obtain a better original or enlarge its display with context; color processing cannot restore missing information. |

A single RGB value can represent a letter, background or highlight. Its semantic role comes from visual inspection and provenance. Region rules reduce the scope of a change; they do not prove the segmentation correct.

## Compare a targeted revision

Retain a conservative baseline. Change one region or one justified setting at a time and rerun from the original under a new output name. Compare the actual feature that motivated the change, and the mask's newly selected pixels. Prefer the baseline if the revision only looks cleaner when magnified but weakens a bond, label, outline or shading cue at presentation size.

Residual edge colors may already mix foreground and the original matte. Exact-neutral or bright inversion cannot generally separate that mixture. Erosion, smoothing, aggressive thresholding and inferred alpha-unmatting can remove real strokes or change color/geometry; they are not defaults for publication evidence. Retain the fringe, rerender from source, or use a light panel.

## Acceptance record

Keep a short record with the image, for example:

- Source and selected variant: filenames / manifest.
- Purpose and viewing scale: where the image will appear; actual-size preview or intended slide placement.
- Content checked: named labels, category colors, structures, arrows and data marks.
- Pixel verification: passed / failed / not applicable to source-code rerendering.
- Visual result: accepted / accepted with residual fringe / rejected / pending.
- Remaining issue and location: specific observation, not a generic quality score.
- Reviewer: agent visual check or user decision, stated separately.

Do not require zero white pixels: labels, outlines and highlights may intentionally be white. Do not interpret a passing replay as proof of scientific equivalence or automatically mark visual review passed.

## Transferable examples

- A flat two-color chain schematic may retain black letters inside filled colored circles while its page background and connecting lines are inverted. Protect the filled label areas.
- A colored stick model with residue labels and a curved arrow needs separate treatment for background, annotation and shaded structure. Small residual rims may be preferable to removing legitimate structural edges.
- A mixed figure containing a gel and a line schematic can adapt the schematic while preserving every gel pixel on its original background.

These are decision patterns, not fixed coordinate templates. Real paper images and user attachments should remain outside the reusable package unless their publication is specifically intended and appropriate.
