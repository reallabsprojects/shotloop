"""Offline release checks. No external API or account is used."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
TOOLS = Path(os.environ.get("TEST_SKILL_DIR", ROOT/"skills"/"design-social-content"))/"scripts"
sys.path.insert(0,str(TOOLS))
import sources
import collect
import trends
import brand

DATA = ROOT/"examples"
STAMP = "2024-01-03T00:00:00Z"


def cli(tool,*params,ok=True):
    p = subprocess.run([sys.executable,str(TOOLS/(tool+".py")),*map(str,params)],capture_output=True,text=True)
    if (p.returncode==0) != ok:
        raise AssertionError((p.stdout,p.stderr))
    return json.loads(p.stdout) if p.stdout else p.stderr


class Offline(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.t=Path(tmp.name)
        self.out=self.t/"new"
        self.path=self.t/"input.json"

    def run_import(self,source, *more,ok=True):
        return cli("collect","import","Instagram",source,"--as-of",STAMP,"--source","offline",
                   "--origin","fixture","--out",self.out,*more,ok=ok)

    def test_matched_learning(self):
        self.assertTrue(self.run_import(DATA/"reels.csv")["matched"])
        result=cli("learn","measure",self.out/"matched.csv",DATA/"plan.json")
        self.assertEqual(result["verdict"],"hold_guardrail")
        self.assertEqual(result["baseline"]["sends_per_1k_reach"],10)
        cli("learn","measure",self.out/"matched.csv",DATA/"plan.json","--out",self.t/"profile",ok=False)
        self.assertFalse((self.t/"profile").exists())

    def test_persian_ignore_notes_and_keep_zero(self):
        self.run_import(DATA/"mapped.fa.csv","--map",DATA/"columns.fa.json")
        records=json.loads((self.out/"evidence.json").read_text(encoding="utf-8"))["observations"]
        self.assertEqual(records[0]["metrics"]["reach"],1500)
        self.assertEqual(records[2]["metrics"],{"reach":0,"shares":0})
        self.assertIn("avg_watch_s",records[2]["absent_in_row"])
        self.assertFalse((self.out/"matched.csv").exists())

    def test_reject_incomplete_or_unsafe(self):
        for value in ["12K","-8","=5+9","1.2"]:
            self.path.write_text(json.dumps([{"post_id":"A","views":value}]))
            self.run_import(self.path,ok=False)
            self.assertFalse(self.out.exists())
        self.path.write_text(json.dumps([{"post_id":"A","views":1}]*2))
        self.run_import(self.path,ok=False)

    def test_immutable(self):
        self.run_import(DATA/"reels.csv")
        self.run_import(DATA/"reels.csv",ok=False)

    def test_missing_key(self):
        with patch.dict(os.environ,{},clear=True):
            with self.assertRaises(ValueError):
                sources.pull("youtube",["ABCDEFGHIJK"])

    def test_yt_research(self):
        key="ABCDEFGHIJK"
        with patch.dict(os.environ,{"YOUTUBE_API_KEY":"offline-test"}), patch.object(sources,"request",
            side_effect=[{"items":[{"id":{"videoId":key}}]},{"items":[{"id":key,"statistics":{"viewCount":"91"}}]}]) as api:
            ids,rows=sources.discover("post", "CA", 1)
            self.assertEqual(ids,[key])
            self.assertEqual(rows[0][1],{"views":"91"})
            self.assertEqual(api.call_count,2)
            self.assertNotIn("offline-test",str(api.call_args.args[:2]))

    def test_ig_single(self):
        data={"data":[{"name":"saved","period":"lifetime","values":[{"value":43}],"id":"123/insights/saved/lifetime"}]}
        with patch.dict(os.environ,{"INSTAGRAM_API_VERSION":"v24.0","INSTAGRAM_ACCESS_TOKEN":"offline-test"}),patch.object(sources,"request",return_value=data):
            self.assertEqual(sources.pull("instagram",["123"],"saved")[0][1],{"saves":43})
            data["data"][0]["period"]="day"
            with self.assertRaises(ValueError):
                sources.pull("instagram",["123"])

    def test_tiktok(self):
        stub={"error":{"code":"ok"},"data":{"videos":[{"id":"123","view_count":32,"share_count":5}]}}
        with patch.dict(os.environ,{"TIKTOK_ACCESS_TOKEN":"offline-test"}),patch.object(sources,"request",return_value=stub) as api:
            self.assertEqual(sources.pull("tiktok",["123"])[0][1],{"views":32,"shares":5})
            self.assertEqual(api.call_args.args[3]["filters"]["video_ids"],["123"])

    def test_public_repo(self):
        self.path.write_text(json.dumps({"full_name":"a/b","private":False,"stargazers_count":19,"forks_count":2}))
        rep=cli("collect","replay","github",self.path,"--as-of",STAMP,"--source","demo","--out",self.out)
        self.assertEqual(rep["metrics"],["forks","stars"])
        self.assertEqual(rep["origin"],"captured_response")
        with self.assertRaises(ValueError):
            sources.pull("github",["a/.."])

    def test_brand_mutation(self):
        item=self.t/"mark.txt"
        item.write_text("revision one")
        self.path.write_text(json.dumps({"brand":"test","evidence":"synthetic approval","assets":[
            {"id":"m","role":"logo","rev":"1.0","status":"approved","source":"fixture","path":"mark.txt"}]}))
        brand.update(self.path,self.out)
        self.path.write_text(json.dumps({"brand":"test","need":["logo"],"files":{"m":"mark.txt"}}))
        self.assertTrue(brand.check(self.out,self.path)["ready"])
        item.write_text("revision two")
        self.assertFalse(brand.check(self.out,self.path)["ready"])

    def test_trend_votes(self):
        items=[{"topic":"edit","platform":"demo","surface":"short","market":"fa","metric":"views",
                "cohort":"demo","creator":key,"source":"example/"+key,"id":key,
                "points":[["2024-01-01T00:00Z",2],["2024-01-02T00:00Z",3],[STAMP,7]]} for key in ("a","b")]
        data={"as_of":STAMP,"max_age_h":24,"series":items}
        self.assertEqual(trends.score(data)["groups"][0]["status"],"accelerating_sample")
        items[1]["creator"]="a"
        self.assertEqual(trends.score(data)["groups"][0]["status"],"one_source_watch")


if __name__=="__main__":
    unittest.main()
