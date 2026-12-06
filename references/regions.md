# Region-aware adaptation (0.3.0)

Use this route when a mixed figure needs different treatment for background, text, structural outlines and colored legends, or exact-neutral inversion leaves a fringe of near-white pixels. Start again from the original light-background image, not a previously inverted screenshot. Keep previously accepted variants for comparison.

This is **human-specified segmentation plus deterministic pixel rules**. RGB alone cannot distinguish background from white labels, highlights, density or measurement intensity. Inspect the actual source before defining regions. For measured panels, protect the data; exterior connectivity is a candidate-background heuristic, not proof of a pixel's meaning. If boundaries cannot be identified reliably, retain a light panel. Avoid increasing tolerance or deleting every white spot simply to get a cleaner silhouette.

## Configuration and commands

`region_theme.py` is self-contained apart from NumPy and Pillow. It does not change the legacy `pixel_theme.py` behavior.

```bash
python scripts/region_theme.py init original.png regions.json
# Inspect original.png and edit regions.json before applying.
python scripts/region_theme.py apply original.png dark_region.png --config regions.json
python scripts/region_theme.py verify dark_region.json --source original.png
```

The `init` command writes the source hash and dimensions automatically, with one whole-image `keep` region. It refuses to overwrite an existing configuration. This is deliberately a no-op until you define visually reviewed regions; it is not automatic segmentation.

A configuration is bound to the exact source file hash and decoded width/height. Compute the hash with `shasum -a 256 original.png`; read dimensions from the original PNG. Do not reuse coordinates after cropping or resizing without inspecting and defining a new configuration. All rectangles are **[x, y, width, height]**, zero-based, with exclusive right/bottom edges. A region may contain several rectangles; their union is its area. Coordinates outside the image are rejected, not clipped.

Example schema for a hypothetical 640 x 360 image (replace the hash and define the regions from the actual source):

```json
{
  "schema": "region-theme/v1",
  "source_sha256": "REPLACE_WITH_ACTUAL_64_CHARACTER_SHA256",
  "size": [640, 360],
  "regions": [
    {
      "name": "labels-and-background",
      "reason": "Neutral text and white page background; structure overrides follow",
      "rects": [[0, 0, 640, 360]],
      "mode": "neutral-invert",
      "tolerance": 20
    },
    {
      "name": "shaded-object-background",
      "reason": "Preserve object shading; select bright background reachable from canvas edges",
      "rects": [[20, 70, 260, 250]],
      "mode": "exterior-bright-invert",
      "tolerance": 20,
      "min_channel": 220
    },
    {
      "name": "line-schematic-background",
      "reason": "Reviewed enclosed white spaces are background, not measured brightness",
      "rects": [[330, 70, 280, 190]],
      "mode": "bright-invert",
      "tolerance": 20,
      "min_channel": 220
    }
  ],
  "protect": [[330, 280, 120, 35]]
}
```

Uncovered pixels stay unchanged. **Later regions replace earlier rules over their entire area**, including clearing an earlier selection where the later rule does not match. `protect` always wins, independent of ordering. Each region requires a unique name and a reason documenting its visual role.

## Modes

- `keep`: leave all pixels in this region unchanged.
- `neutral-invert`: select original pixels with `max(R,G,B)-min(R,G,B) <= tolerance`.
- `bright-invert`: additionally require `min(R,G,B) >= min_channel`. Useful for reviewed near-white background within schematics, including enclosed blank spaces. It can also select real highlights; geometry and inspection remain necessary.
- `exterior-bright-invert`: use the same bright criterion, but only select candidates reachable by four-neighbor paths from the original canvas border. Traversal uses the full original image, excludes protected rectangles, and selection is then restricted to the region. It does not automatically use the region's boundary as a seed. This preserves enclosed bright spots instead of assuming that they are background. A narrow bright connection can still lead into foreground; inspect the mask.

For an isolated panel whose background does not reach the canvas border, an exterior rule may use `"seeds": [[x,y], ...]` to **replace** border seeds with manually identified background pixels. Seeds must pass the bright criterion and cannot be protected; otherwise processing fails. Paths can travel outside the region through eligible image pixels. Use protection rectangles as barriers where appropriate; do not mistake connectivity for object recognition.

Tolerance is an integer from 0 to 32, default 0. Bright modes require an explicit minimum channel, 1–255. **20 and 220 are example settings, not universal defaults.** With positive tolerance some weakly colored pixels may change. Say “pixels outside the mask are unchanged,” not “all colored pixels are unchanged.”

All selections are computed on the original pixels. The selected RGB channels become `255 - channel`; alpha, pixel positions and dimensions do not change. For example `(255,254,255)` becomes `(0,1,0)`, a near-black pixel, not a hard threshold to pure black. There is no erosion, inpainting, blur, smoothing, sharpening, resampling, alpha unmatting or generated reconstruction. This mode does not solve every antialiasing/matte problem; thin colored fringes may remain.

## Review and verification

The output stem has five files:

- `.png`: adapted RGBA image.
- `.mask.png`: exact selected pixels, 255 selected / 0 unchanged.
- `.review.png`: unconnected bright candidates left unchanged by the effective exterior rules. It is **not a complete map of all uncertain pixels**; semantic ambiguity can also exist inside the selected mask.
- `.comparison.png`: original and adapted, shown at original pixel resolution on the same checkerboard for transparent inputs.
- `.json`: embedded config, per-region counts, source/output/mask/script hashes, runtime versions and pending visual-review status.

Existing files and sidecars are never overwritten. Accepted inputs are 8-bit L/LA/RGB/RGBA PNG; palette, high-bit-depth, animated, rotated-EXIF and grayscale-ICC inputs are refused. Supported color profiles, gamma/chromaticity/sRGB, EXIF and DPI are carried through; arbitrary source metadata is not promised. Alpha is preserved, not reinterpreted.

Verification rereads saved files and recomputes the documented selection and transformation. It checks exact output, masks, hash binding, region counts, alpha, unselected pixels, supported metadata, and original-pixel recovery by inverting the output at the saved mask. Keep the original for attribution and verification. Recovery does not undo a perceptual loss of detail or certify scientific equivalence. The verifier shares the transform implementation; unit tests independently check expected pixels, connectivity, region precedence, protection and tampering.

Inspect the full-resolution output, both masks and relevant magnified edges. Compare original structural shading, weak lines, legends, signs and labels. Record acceptance or rejection and any remaining fringe in the task's provenance record; do not mark visual review passed solely because replay passed. Replacing slide assets and publishing an updated skill are separate actions, outside this helper's scope.

## Runnable synthetic example

```bash
python examples/make_region_example.py /tmp/region-demo-new
```

This creates a source, source-bound config, output and verification report in a new directory. The drawing is synthetic; it demonstrates near-white fringe removal, retention of an enclosed highlight and preservation of black text on a colored label. Keep real paper examples and project paths outside the reusable skill package.

For label protection, residual fringes and stopping decisions, see [visual decisions](visual-decisions.md). Keep the script version recorded with existing manifests: the verifier also checks script hashes, so an updated script is not a retroactive certification of older outputs.
