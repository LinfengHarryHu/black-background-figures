import copy
import importlib.util
import json
from pathlib import Path
import struct
import tempfile
import unittest
import numpy as np
from PIL import Image,PngImagePlugin

SCRIPT=Path(__file__).resolve().parents[1]/'scripts/region_theme.py'
spec=importlib.util.spec_from_file_location('region_theme',SCRIPT)
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)

def config(w,h,regions=None,protect=None):
    return {'schema':r.SCHEMA,'source_sha256':'0'*64,'size':[w,h],
        'regions':regions or [region('whole',[0,0,w,h])],'protect':protect or []}

def region(name,rect,mode='neutral-invert',**kw):
    return {'name':name,'reason':'Explicit test region','rects':[rect],'mode':mode,**kw}

class RegionTests(unittest.TestCase):
    def test_nearwhite_and_colored_pixels(self):
        a=np.array([[[255,254,255,255],[240,120,170,200],[0,0,0,127]]],dtype=np.uint8)
        b,m,_,_=r.transform(a,config(3,1,[region('text',[0,0,3,1],tolerance=20)]))
        self.assertEqual(b[0].tolist(),[[0,1,0,255],[240,120,170,200],[255,255,255,127]])
        self.assertEqual(m.tolist(),[[True,False,True]])

    def test_default_keep_outside_regions(self):
        a=np.full((2,3,4),255,np.uint8)
        b,_,_,_=r.transform(a,config(3,2,[region('one',[1,0,1,1])]))
        self.assertEqual(b[0,1].tolist(),[0,0,0,255]);self.assertTrue(np.array_equal(b[1],a[1]))

    def test_later_region_clears_earlier_selection(self):
        a=np.array([[[0,0,0,255],[255,254,255,255]]],np.uint8)
        c=config(2,1,[region('text',[0,0,2,1],tolerance=20),region('structure',[0,0,2,1],'bright-invert',tolerance=20,min_channel=220)])
        b,_,_,_=r.transform(a,c)
        self.assertEqual(b[0,0].tolist(),a[0,0].tolist());self.assertEqual(b[0,1].tolist(),[0,1,0,255])

    def test_protection_wins_even_over_later_rules(self):
        a=np.array([[[255,255,255,255],[0,0,0,255]]],np.uint8)
        c=config(2,1,[region('first',[0,0,2,1]),region('last',[0,0,2,1])],[[0,0,2,1]])
        b,m,_,_=r.transform(a,c);self.assertTrue(np.array_equal(a,b));self.assertFalse(m.any())

    def test_enclosed_highlight_retained(self):
        a=np.full((7,7,4),255,np.uint8);a[1:6,1:6,:3]=[200,80,130];a[3,3,:3]=[254,255,255]
        c=config(7,7,[region('density',[0,0,7,7],'exterior-bright-invert',tolerance=20,min_channel=220)])
        b,m,review,_=r.transform(a,c)
        self.assertEqual(b[0,0].tolist(),[0,0,0,255]);self.assertEqual(b[3,3].tolist(),a[3,3].tolist())
        self.assertTrue(review[3,3]);self.assertFalse(m[3,3])

    def test_explicit_seed_selects_enclosed_panel(self):
        a=np.zeros((5,5,4),np.uint8);a[:,:,3]=255;a[1:4,1:4,:3]=255
        c=config(5,5,[region('panel',[0,0,5,5],'exterior-bright-invert',min_channel=240,seeds=[[2,2]])])
        b,m,_,_=r.transform(a,c);self.assertEqual(int(m.sum()),9)
        c['regions'][0]['seeds']=[[0,0]]
        with self.assertRaises(ValueError):r.transform(a,c)

    def test_four_connectivity_no_diagonal_leak(self):
        candidate=np.eye(3,dtype=bool)
        out=r.flood(candidate,[[0,0]])
        self.assertEqual(int(out.sum()),1)

    def test_protection_is_connectivity_barrier(self):
        a=np.zeros((5,7,4),np.uint8);a[:,:,3]=255;a[2,:,:3]=255
        c=config(7,5,[region('background',[0,0,7,5],'exterior-bright-invert',min_channel=240,seeds=[[0,2]])],[[3,0,1,5]])
        _,m,review,_=r.transform(a,c)
        self.assertTrue(m[2,2]);self.assertFalse(m[2,4]);self.assertTrue(review[2,4])

    def test_invalid_configs_fail_closed(self):
        a=np.full((2,2,4),255,np.uint8)
        bad=[]
        for key,value in [('mode','invent'),('tolerance',33),('rects',[[0,0,3,2]]),('reason',''),('typo',1)]:
            c=config(2,2);c['regions'][0][key]=value;bad.append(c)
        c=config(2,2);c['regions'].append(copy.deepcopy(c['regions'][0]));bad.append(c)
        c=config(2,2);c['size']=[3,2];bad.append(c)
        for c in bad:
            with self.subTest(c=c),self.assertRaises(ValueError):r.transform(a,c)

    def make_files(self,base):
        a=np.array([[[255,254,255,255],[200,80,130,200]],[[0,0,0,123],[255,255,255,0]]],np.uint8)
        src=base/'source.png';dst=base/'out.png'
        info=PngImagePlugin.PngInfo();info.add(b'gAMA',struct.pack('>I',45455))
        Image.fromarray(a).save(src,pnginfo=info,dpi=(144,144))
        c=config(2,2,[region('whole',[0,0,2,2],tolerance=20)])
        c['source_sha256']=r.sha(src.read_bytes())
        return src,dst,c

    def test_saved_replay_inverse_metadata_alpha(self):
        with tempfile.TemporaryDirectory() as td:
            src,dst,c=self.make_files(Path(td));r.adapt(src,dst,c)
            result=r.verify(dst.with_suffix('.json'),src)
            self.assertTrue(result['passed'],result)

    def test_hash_binding_rejects_wrong_source(self):
        with tempfile.TemporaryDirectory() as td:
            src,dst,c=self.make_files(Path(td));c['source_sha256']='0'*64
            with self.assertRaises(ValueError):r.adapt(src,dst,c)
            self.assertFalse(dst.exists())

    def test_existing_output_or_sidecar_never_overwritten(self):
        with tempfile.TemporaryDirectory() as td:
            src,dst,c=self.make_files(Path(td));side=dst.with_suffix('.review.png');side.write_bytes(b'keep')
            with self.assertRaises(ValueError):r.adapt(src,dst,c)
            self.assertEqual(side.read_bytes(),b'keep');self.assertFalse(dst.exists())

    def test_output_tampering_detected(self):
        with tempfile.TemporaryDirectory() as td:
            src,dst,c=self.make_files(Path(td));r.adapt(src,dst,c)
            a=np.array(Image.open(dst));a[0,0,0]=90;Image.fromarray(a).save(dst)
            self.assertFalse(r.verify(dst.with_suffix('.json'),src)['passed'])

    def test_mask_tampering_detected(self):
        with tempfile.TemporaryDirectory() as td:
            src,dst,c=self.make_files(Path(td));r.adapt(src,dst,c)
            mask=dst.with_suffix('.mask.png');Image.new('L',(2,2),0).save(mask)
            result=r.verify(dst.with_suffix('.json'),src)
            self.assertFalse(result['passed']);self.assertFalse(result['checks']['saved_mask_inverse'])

    def test_initialized_config_is_source_bound_and_keeps_all_pixels(self):
        with tempfile.TemporaryDirectory() as td:
            src, dst, _ = self.make_files(Path(td))
            cfg_path = Path(td)/'regions.json'
            r.initialize(src, cfg_path)
            cfg = json.loads(cfg_path.read_text())
            self.assertEqual(cfg['source_sha256'], r.sha(src.read_bytes()))
            self.assertEqual(cfg['size'], [2, 2])
            r.adapt(src, dst, cfg)
            self.assertTrue(np.array_equal(np.array(Image.open(src)), np.array(Image.open(dst))))
            self.assertTrue(r.verify(dst.with_suffix('.json'), src)['passed'])

    def test_initialize_does_not_overwrite_source_or_config(self):
        with tempfile.TemporaryDirectory() as td:
            src, _, _ = self.make_files(Path(td))
            original = src.read_bytes()
            with self.assertRaises(ValueError):
                r.initialize(src, src)
            cfg_path = Path(td)/'regions.json'
            cfg_path.write_text('keep existing config')
            with self.assertRaises(FileExistsError):
                r.initialize(src, cfg_path)
            self.assertEqual(cfg_path.read_text(), 'keep existing config')
            self.assertEqual(src.read_bytes(), original)

    def test_readable_black_and_white_label_text_is_protected(self):
        a = np.array([[[255,255,255,255], [0,0,0,255], [255,255,255,255],
                       [240,120,170,255]]], np.uint8)
        c = config(4,1,protect=[[1,0,3,1]])
        b,m,_,_ = r.transform(a,c)
        self.assertEqual(b[0,0].tolist(),[0,0,0,255])
        self.assertTrue(np.array_equal(a[0,1:], b[0,1:]))
        self.assertEqual(m.tolist(), [[True,False,False,False]])

    def test_palette_input_refused(self):
        with tempfile.TemporaryDirectory() as td:
            src=Path(td)/'palette.png';Image.new('P',(2,2)).save(src)
            with self.assertRaises(ValueError):r.read_image(src)

if __name__=='__main__':unittest.main()
