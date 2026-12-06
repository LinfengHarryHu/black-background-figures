"""Create a synthetic mixed-role image and exercise the region-aware CLI library."""
import json
from pathlib import Path
import sys
from PIL import Image, ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from region_theme import adapt,verify,sha

def main():
    base=Path(sys.argv[1]);base.mkdir(parents=True,exist_ok=False)
    im=Image.new('RGB',(640,360),'white');d=ImageDraw.Draw(im)
    d.text((24,20),'SYNTHETIC: labels, shaded object, schematic and protected legend',fill='black')
    d.ellipse((58,78,252,307),fill=(255,254,255))
    d.ellipse((66,86,244,299),fill=(220,90,150),outline='black',width=3)
    d.ellipse((104,133,132,154),fill='white')
    d.line([(355,100),(430,180),(550,100),(580,220)],fill=(254,255,255),width=16)
    d.line([(355,100),(430,180),(550,100),(580,220)],fill='black',width=8)
    d.line([(355,100),(430,180),(550,100),(580,220)],fill=(80,170,115),width=5)
    d.rectangle((330,280,449,314),fill=(255,210,80));d.text((340,290),'KEEP BLACK TEXT',fill='black')
    src=base/'synthetic_original.png';im.save(src)
    cfg={'schema':'region-theme/v1','source_sha256':sha(src.read_bytes()),'size':[640,360],
      'regions':[
       {'name':'text-background','reason':'Neutral title and page background','rects':[[0,0,640,360]],'mode':'neutral-invert','tolerance':20},
       {'name':'shaded-object','reason':'Preserve internal shading and enclosed highlight','rects':[[20,70,260,250]],'mode':'exterior-bright-invert','tolerance':20,'min_channel':220},
       {'name':'schematic','reason':'Reviewed background around colored lines; keep dark outline','rects':[[330,70,280,190]],'mode':'bright-invert','tolerance':20,'min_channel':220}],
      'protect':[[330,280,120,35]]}
    (base/'regions.json').write_text(json.dumps(cfg,indent=2)+'\n')
    adapt(src,base/'region_dark.png',cfg)
    result=verify(base/'region_dark.json',src)
    (base/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'directory':str(base),'passed':result['passed']}))
    if not result['passed']:raise SystemExit(1)
if __name__=='__main__':main()
