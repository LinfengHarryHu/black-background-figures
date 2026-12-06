# CLI details

## Inputs

Use Python 3.9+, NumPy and Pillow with 8-bit L/LA/RGB/RGBA PNGs. The helpers reject high-bit-depth, indexed, animated and non-identity EXIF-oriented inputs. Retain raw scientific files; a PNG export is a separate documented step. Grayscale ICC profiles require a separate RGB export. Supported color profiles and color-metadata chunks are retained; arbitrary source-file metadata is not guaranteed.

## Simple figures

`pixel_theme.py` defaults to exact-neutral inversion: selected RGB channels become `255 - channel`; alpha, dimensions and positions stay unchanged. `--chroma-tolerance` from 0 to 32 includes increasingly non-neutral colors. With a nonzero tolerance, do not claim that every colored pixel is unchanged.

Repeat `--protect x,y,width,height` to exclude rectangles in original pixel coordinates. `--color-map map.json` accepts explicit `#RRGGBB` pairs, applied to original colors before inversion. Keep category and legend mappings consistent. Maps merging distinct observed colors are rejected; arbitrary maps do not have the neutral-inversion inverse guarantee.

```bash
python scripts/pixel_theme.py original.png dark.png --kind line-art --protect 10,20,80,40
python scripts/verify_theme.py dark.json --source original.png
```

For a byte-identical measurement copy:

```bash
python scripts/pixel_theme.py gel.png gel_copy.png --kind measurement --mode keep
```

## Mixed figures and records

See [region configuration](regions.md) for local neutral, bright-only and exterior-connected rules. The source-bound initializer creates a keep-only config. All outputs and audit sidecars refuse overwrites; choose a new name for another attempt. Source paths are basenames; use verifier path overrides when moving assets.

Records contain file/pixel hashes, dimensions, settings, tool and runtime versions. Verification reopens saved files and replays the transformation, checking pixels, masks, alpha and supported color metadata. For neutral inversion, the saved mask can restore the original decoded pixels. These checks do not establish source authenticity or visual equivalence; see [verification](verification.md).

Run the package tests with `python -m unittest discover -s tests -v`.
