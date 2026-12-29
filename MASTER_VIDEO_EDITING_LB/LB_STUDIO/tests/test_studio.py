import tempfile
from pathlib import Path
import json
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio as s

class TestStudio(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d=Path(tmp.name)
        original=s.PRIVATE
        self.addCleanup(setattr,s,"PRIVATE",original)
        s.PRIVATE=self.d
        s.register("sample","Sample",["A","B"])
        self.d=self.d/"sample"
        for v in "AB":
            (self.d/f"beats-{v}.json").write_text(json.dumps({"duration_s":10,"sections":[{"start":0,"title":"opener"},{"start":1.5,"title":"next"}]}))
        self.case=dict(type="instagram",source="test",account="test",date="2026-01-01",project="sample",hours=24,audience="trial",
            rows=[dict(variant=v,post=v,duration_s=10,avg_watch_s=i,reach=200,shares=i) for i,v in enumerate("AB",3)])
    def test_viewer_study(self):
        brief=s.load(s.ED.parent/'assets/pilot.json')
        brief['story']['duration_s']=10
        brief['snapshots']=[]
        viewers=self.d/'viewers.csv'
        viewers.write_text((s.ED.parent/'assets/viewers.csv').read_text(encoding='utf8'),encoding='utf8')
        payload=dict(type='viewer-study',project='sample',csv='viewers',study=brief)
        first=s.validate_evidence(self.d,payload)
        self.assertEqual(first['review']['viewer_feedback']['B']['viewers'],3)
        self.assertNotIn("hand disappeared",json.dumps(first))
        with viewers.open('a',encoding='utf8') as f:
            f.write('A,other,opening,liked,0.4,Clear\n')
        self.assertNotEqual(first['viewer_file_hash'],s.validate_evidence(self.d,payload)['viewer_file_hash'])
        brief['story']['duration_s']=8
        with self.assertRaises(ValueError):
            s.validate_evidence(self.d,payload)
    def test_two(self):
        r=s.validate_evidence(self.d,self.case)["review"]["second_minus_first"]
        self.assertEqual(r['shares_per_1000'],5)
        self.assertEqual(r['watch_ratio_pct'],10)
    def test_one(self):
        self.case['rows'].pop()
        self.assertEqual(s.validate_evidence(self.d,self.case)['share_rate'],15)
    def test_bad(self):
        for k,v in [('post','A'),('reach',0),('duration_s',12),('variant','X'),('shares',-3),('avg_watch_s','nan')]:
            test=json.loads(json.dumps(self.case))
            test["rows"][1][k]=v
            with self.subTest(field=k),self.assertRaises(ValueError):
                s.validate_evidence(self.d,test)
    def test_youtube(self):
        self.case['type']='youtube'
        self.case['rows']=[dict(variant='A',duration_s=10,post='clip',curve=[[0,98],[1.56,70],[2,76]])]
        self.assertEqual(s.validate_evidence(self.d,self.case)['review']['drops'][0]['to_section'],'next')
    def test_comments(self):
        x=dict(type='feedback',project='sample',pick='B',note='I like the opening.')
        f=self.d/'review.json'
        f.write_text(json.dumps(x))
        s.ingest('sample',f)
        s.ingest('sample',f)
        self.assertEqual(len(list((self.d/'evidence').glob('*.json'))),1)
    def test_escape(self):
        with self.assertRaises(ValueError):
            s.project('../data')
    def test_note(self):
        s.add_event('sample','visible','change','creator','sample')
        self.assertEqual(json.loads((s.PRIVATE/'decisions.jsonl').read_text())['next'],'change')
