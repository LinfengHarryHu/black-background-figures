"""Human-defined region masks and reproducible neutral inversion; no semantic segmentation."""
import argparse
from collections import deque
import hashlib
import io
import json
from pathlib import Path
import platform
import re
import struct

import numpy as np
from PIL import Image, ImageDraw, PngImagePlugin, __version__ as PILLOW_VERSION

VERSION = '0.3.0'
SCHEMA = 'region-theme/v1'
MODES = {'keep', 'neutral-invert', 'bright-invert', 'exterior-bright-invert'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_image(path):
    data = Path(path).read_bytes()
    if len(data) < 33 or data[:8] != b'\x89PNG\r\n\x1a\n' or data[12:16] != b'IHDR':
        raise ValueError('Input must be an 8-bit PNG presentation copy')
    if data[24] != 8 or data[25] not in (0, 2, 4, 6):
        raise ValueError('Only 8-bit L/LA/RGB/RGBA PNG is supported')
    im = Image.open(io.BytesIO(data))
    if getattr(im, 'n_frames', 1) != 1 or im.getexif().get(274, 1) != 1:
        raise ValueError('Animated or rotated-EXIF inputs are unsupported')
    im.load()
    if im.mode in ('L', 'LA') and 'icc_profile' in im.info:
        raise ValueError('Grayscale ICC input needs a separately documented RGB export')
    return data, im, np.array(im.convert('RGBA'))


def color_metadata(data, im):
    info = PngImagePlugin.PngInfo()
    pos = 8
    while pos < len(data):
        size = struct.unpack('>I', data[pos:pos+4])[0]
        tag = data[pos+4:pos+8]
        if tag in (b'gAMA', b'sRGB', b'cHRM', b'pHYs'):
            info.add(tag, data[pos+8:pos+8+size])
        pos += size + 12
    return {'pnginfo': info, **{k: im.info[k] for k in ('icc_profile', 'exif', 'dpi') if k in im.info}}


def png_bytes(im, **kwargs):
    buf = io.BytesIO()
    im.save(buf, format='PNG', **kwargs)
    return buf.getvalue()


def integer(value, low, high, label):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f'{label} must be an integer in [{low}, {high}]')
    return value


def geometry_mask(rects, size):
    """Union of half-open x,y,width,height rectangles; never silently clip."""
    w, h = size
    if not isinstance(rects, list) or not rects:
        raise ValueError('rects must be a nonempty list')
    mask = np.zeros((h, w), dtype=bool)
    for r in rects:
        if not isinstance(r, list) or len(r) != 4:
            raise ValueError('Each rectangle is [x, y, width, height]')
        x = integer(r[0], 0, w-1, 'x'); y = integer(r[1], 0, h-1, 'y')
        rw = integer(r[2], 1, w-x, 'width'); rh = integer(r[3], 1, h-y, 'height')
        mask[y:y+rh, x:x+rw] = True
    return mask


def validate_config(config, size, source_hash=None):
    if not isinstance(config, dict):
        raise ValueError('Config must be an object')
    allowed = {'schema', 'source_sha256', 'size', 'regions', 'protect'}
    if set(config) - allowed or config.get('schema') != SCHEMA:
        raise ValueError('Unsupported config schema or unknown fields')
    if config.get('size') != list(size):
        raise ValueError('Config size does not match the original image')
    digest = config.get('source_sha256', '')
    if not isinstance(digest, str) or not re.fullmatch('[0-9a-f]{64}', digest):
        raise ValueError('Config requires the original source SHA-256')
    if source_hash is not None and digest != source_hash:
        raise ValueError('Config source hash mismatch: do not reuse regions on another image')
    regions = config.get('regions')
    if not isinstance(regions, list) or not regions:
        raise ValueError('Config must contain regions')
    seen = set()
    for r in regions:
        if not isinstance(r, dict) or set(r) - {'name', 'reason', 'rects', 'mode', 'tolerance', 'min_channel', 'seeds'}:
            raise ValueError('Invalid region or unknown region fields')
        name = r.get('name')
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError('Region names must be nonempty and unique')
        seen.add(name)
        if not isinstance(r.get('reason'), str) or not r['reason'].strip():
            raise ValueError('Each region requires a reason identifying its visual role')
        geometry_mask(r.get('rects'), size)
        mode = r.get('mode')
        if mode not in MODES:
            raise ValueError('Unknown region mode')
        integer(r.get('tolerance', 0), 0, 32, 'tolerance')
        if mode in ('bright-invert', 'exterior-bright-invert'):
            integer(r.get('min_channel'), 1, 255, 'min_channel')
        elif 'min_channel' in r or 'seeds' in r:
            raise ValueError('Brightness/seeds only apply to bright modes')
        if 'seeds' in r:
            if mode != 'exterior-bright-invert' or not isinstance(r['seeds'], list) or not r['seeds']:
                raise ValueError('seeds requires a nonempty list for exterior-bright-invert')
            for seed in r['seeds']:
                if not isinstance(seed, list) or len(seed) != 2:
                    raise ValueError('Seed is [x,y]')
                integer(seed[0], 0, size[0]-1, 'seed x'); integer(seed[1], 0, size[1]-1, 'seed y')
    if config.get('protect'):
        geometry_mask(config['protect'], size)
    elif config.get('protect', []) != []:
        raise ValueError('protect must be a list of rectangles')
    return config


def flood(candidate, seeds=None):
    """Four-connected traversal on original-image candidates, not edited pixels."""
    h, w = candidate.shape
    visited = np.zeros((h, w), bool)
    if seeds is None:
        seeds = [(x, 0) for x in range(w)] + [(x, h-1) for x in range(w)]
        seeds += [(0, y) for y in range(h)] + [(w-1, y) for y in range(h)]
    elif any(not candidate[y, x] for x, y in seeds):
        raise ValueError('Every explicit seed must be a bright near-neutral candidate')
    q = deque()
    for x, y in seeds:
        if candidate[y, x] and not visited[y, x]:
            visited[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for ny, nx in ((y-1,x), (y+1,x), (y,x-1), (y,x+1)):
            if 0 <= ny < h and 0 <= nx < w and candidate[ny,nx] and not visited[ny,nx]:
                visited[ny,nx] = True; q.append((ny,nx))
    return visited


def transform(original, config):
    h, w = original.shape[:2]
    validate_config(config, [w, h])
    rgb = original[:, :, :3]
    chroma = np.ptp(rgb.astype(np.int16), axis=2)
    low = rgb.min(2)
    selected = np.zeros((h, w), bool)
    protected = geometry_mask(config['protect'], [w,h]) if config.get('protect') else np.zeros((h,w), bool)
    owners = np.zeros((h,w), np.uint32)
    candidates = []
    excluded = []
    for i, r in enumerate(config['regions'], 1):
        region = geometry_mask(r['rects'], [w,h])
        neutral = chroma <= r.get('tolerance', 0)
        mode = r['mode']
        bright = neutral & (low >= r.get('min_channel', 1))
        rejected = np.zeros((h,w), bool)
        if mode == 'keep':
            match = np.zeros((h,w), bool)
        elif mode == 'neutral-invert':
            match = neutral
        elif mode == 'bright-invert':
            match = bright
        else:
            # Protection is a traversal barrier too, to avoid crossing a protected area.
            reachable = flood(bright & ~protected, r.get('seeds'))
            match = reachable
            rejected = bright & ~reachable
        # Last matching REGION wins, even if its pixel rule does not select a pixel.
        selected[region] = match[region]
        owners[region] = i
        candidates.append((r['name'], region))
        excluded.append(rejected & region)
    selected[protected] = False
    review = np.zeros((h,w), bool)
    stats = []
    for i, ((name, area), rejected) in enumerate(zip(candidates, excluded), 1):
        effective = (owners == i) & ~protected
        review |= rejected & effective
        stats.append({'name':name, 'effective_pixels':int(effective.sum()),
                      'selected_pixels':int((effective & selected).sum()),
                      'unconnected_bright_pixels_kept':int((rejected & effective).sum())})
    result = original.copy()
    result[selected, :3] = 255 - original[selected, :3]
    return result, selected, review, stats


def adapt(source, output, config):
    source, output = Path(source), Path(output)
    if source.resolve() == output.resolve() or output.suffix.lower() != '.png':
        raise ValueError('Output must be a different .png file')
    stem = output.with_suffix('')
    paths = [output] + [Path(str(stem)+ext) for ext in ('.mask.png','.review.png','.comparison.png','.json')]
    if any(p.exists() for p in paths):
        raise ValueError('Output or sidecar already exists; choose a new variant name')
    data, im, original = read_image(source)
    validate_config(config, im.size, sha(data))
    result, mask, review, stats = transform(original, config)
    encoded = png_bytes(Image.fromarray(result), **color_metadata(data, im))
    saved = np.array(Image.open(io.BytesIO(encoded)).convert('RGBA'))
    if not np.array_equal(saved, result):
        raise ValueError('Saved pixels do not match the transform')
    mask_bytes = png_bytes(Image.fromarray(mask.astype(np.uint8)*255))
    review_bytes = png_bytes(Image.fromarray(review.astype(np.uint8)*255))
    w, h = im.size
    yy, xx = np.indices((h,w)); gray = np.where((xx//12+yy//12)%2,175,220).astype(np.uint8)
    bg = Image.fromarray(np.dstack([gray,gray,gray,np.full_like(gray,255)]))
    pair = Image.new('RGB',(2*w,h+40),'#202020')
    for x, arr in ((0,original),(w,result)):
        pair.paste(Image.alpha_composite(bg,Image.fromarray(arr)).convert('RGB'),(x,40))
    draw = ImageDraw.Draw(pair)
    draw.text((8,12),'ORIGINAL',fill='white'); draw.text((w+8,12),'REGION ADAPTATION',fill='white')
    record = {'schema':SCHEMA,'tool_version':VERSION,'config':config,
        'script_sha256':sha(Path(__file__).read_bytes()),
        'source':source.name,'output':output.name,'mask':paths[1].name,'review_mask':paths[2].name,'comparison':paths[3].name,
        'source_sha256':sha(data),'output_sha256':sha(encoded),'mask_sha256':sha(mask_bytes),'review_mask_sha256':sha(review_bytes),
        'source_rgba_sha256':sha(original.tobytes()),'output_rgba_sha256':sha(saved.tobytes()),
        'dimensions':list(im.size),'regions':stats,'pixels_selected':int(mask.sum()),
        'environment':{'python':platform.python_version(),'numpy':np.__version__,'pillow':PILLOW_VERSION},
        'resampling':False,'generative_model_used':False,'visual_review':'pending',
        'claim_boundary':'Manual region semantics; exact color transform does not prove correct segmentation or scientific equivalence.'}
    if source.read_bytes() != data:
        raise ValueError('Source changed during processing')
    payloads = [encoded,mask_bytes,review_bytes,png_bytes(pair),(json.dumps(record,indent=2)+'\n').encode()]
    output.parent.mkdir(parents=True,exist_ok=True)
    for p, payload in zip(paths,payloads):
        with p.open('xb') as f:f.write(payload)
    return record


def verify(record_path, source=None):
    path = Path(record_path); r = json.loads(path.read_text()); base = path.parent
    if r.get('schema') != SCHEMA or r.get('tool_version') != VERSION:
        raise ValueError('Unsupported manifest schema/version')
    src = Path(source) if source else base/r['source']
    data, im, a = read_image(src)
    validate_config(r['config'], im.size, sha(data))
    out_data, out_im, b = read_image(base/r['output'])
    expected, mask, review, stats = transform(a,r['config'])
    mask_bytes = (base/r['mask']).read_bytes(); review_bytes = (base/r['review_mask']).read_bytes()
    saved_mask = np.array(Image.open(io.BytesIO(mask_bytes)))
    checks = {'source_file_hash':sha(data)==r['source_sha256'],
        'output_file_hash':sha(out_data)==r['output_sha256'],
        'mask_file_hash':sha(mask_bytes)==r['mask_sha256'],
        'review_file_hash':sha(review_bytes)==r['review_mask_sha256'],
        'script_hash':sha(Path(__file__).read_bytes())==r['script_sha256'],
        'source_pixel_hash':sha(a.tobytes())==r['source_rgba_sha256'],
        'output_pixel_hash':sha(b.tobytes())==r['output_rgba_sha256'],
        'dimensions':a.shape==b.shape and list(im.size)==r['dimensions'],
        'exact_replay':np.array_equal(b,expected),
        'exact_mask':np.array_equal(saved_mask,mask.astype(np.uint8)*255),
        'exact_review_mask':np.array_equal(np.array(Image.open(io.BytesIO(review_bytes))),review.astype(np.uint8)*255),
        'region_stats':stats==r['regions'],
        'selected_count':int(mask.sum())==r['pixels_selected'],
        'color_metadata':all(im.info.get(k)==out_im.info.get(k) for k in ['icc_profile','gamma','srgb','chromaticity','exif','dpi'])}
    checks['alpha_unchanged'] = a.shape==b.shape and np.array_equal(a[:,:,3],b[:,:,3])
    checks['unselected_unchanged'] = a.shape==b.shape and np.array_equal(a[~mask],b[~mask])
    restored = b.copy()
    if restored.shape==a.shape and saved_mask.shape==mask.shape:
        restore_mask = saved_mask==255
        restored[restore_mask,:3]=255-restored[restore_mask,:3]
    checks['saved_mask_inverse'] = np.array_equal(restored,a)
    return {'passed':all(checks.values()),'checks':checks,'visual_review':r.get('visual_review','pending'),
        'claim_boundary':'Pixel and record verification only; no scientific or perceptual equivalence claim.'}


def initialize(source, config_path):
    """Create a safe, source-bound starting config; never guess semantic regions."""
    source, config_path = Path(source), Path(config_path)
    if source.resolve() == config_path.resolve() or config_path.suffix.lower() != '.json':
        raise ValueError('Config must be a separate .json file')
    data, im, _ = read_image(source)
    config = {'schema': SCHEMA, 'source_sha256': sha(data), 'size': list(im.size),
        'regions': [{'name': 'keep-until-reviewed',
                     'reason': 'No semantic regions selected; inspect source before editing',
                     'rects': [[0, 0, im.width, im.height]], 'mode': 'keep'}],
        'protect': []}
    validate_config(config, im.size, sha(data))
    with config_path.open('x') as f:
        f.write(json.dumps(config, indent=2) + '\n')
    return {'config': str(config_path), 'size': list(im.size),
            'source_sha256': sha(data), 'status': 'No-op config; inspect and edit region roles before adaptation'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='command',required=True)
    i=sub.add_parser('init');i.add_argument('source',type=Path);i.add_argument('config',type=Path)
    a=sub.add_parser('apply');a.add_argument('source',type=Path);a.add_argument('output',type=Path);a.add_argument('--config',type=Path,required=True)
    v=sub.add_parser('verify');v.add_argument('record',type=Path);v.add_argument('--source',type=Path)
    args=p.parse_args()
    try:
        if args.command=='init':result=initialize(args.source,args.config)
        elif args.command=='apply':result=adapt(args.source,args.output,json.loads(args.config.read_text()))
        else:result=verify(args.record,args.source)
    except (ValueError,OSError,TypeError,KeyError) as e:p.exit(2,str(e)+'\n')
    print(json.dumps(result,indent=2))
    if args.command=='verify' and not result['passed']:raise SystemExit(1)


if __name__=='__main__':main()
