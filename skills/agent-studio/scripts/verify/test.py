import tempfile,sys,unittest,hashlib
from pathlib import Path
from datetime import datetime,timezone
sys.path.insert(0,str(Path(__file__).resolve().parent))
from source import inventory
from age import gate
class Test(unittest.TestCase):
    def test_age(self):
        now=datetime(2026,12,20,tzinfo=timezone.utc)
        item=dict(name='test',version='1',source='https://example.org',published='2026-12-13T00:00:00Z')
        gate([item],now)
        for bad in (None,'2026-12-13T00:00:01Z','2026-12-13',''):
            with self.assertRaises(ValueError):gate([item,dict(item,published=bad)],now)
        with self.assertRaises(ValueError):gate([],now)
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            p=root/'example'
            tree=dict(truncated=False,tree=[dict(path='example',type='blob',mode='100644',sha=hashlib.sha1(b'blob 1\0x').hexdigest())])
            p.write_text('x')
            self.assertEqual(len(inventory(root,tree,'')),1)
            with self.assertRaises(ValueError):inventory(root,dict(tree,truncated=True),'')
            p.write_text('y')
            with self.assertRaises(ValueError):inventory(root,tree,'')
            p.unlink()
            with self.assertRaises(ValueError):inventory(root,tree,'')
            p.symlink_to('/dev/null')
            with self.assertRaises(ValueError):inventory(root,tree,'')
unittest.main()
