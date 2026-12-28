import sqlite3
import unittest
from fastapi import FastAPI
from fastapi.testclient import TestClient
import legal_wiki_index as index

class IndexTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(":memory:",check_same_thread=False)
        self.db.row_factory=sqlite3.Row
        self.db.execute("CREATE TABLE posts(id TEXT,tenant TEXT,product TEXT,status TEXT,visibility TEXT,deleted_at TEXT,title TEXT,summary TEXT,body TEXT,external_url TEXT)")
        self.db.executemany("INSERT INTO posts VALUES(?,?,?,?,?,?,?,?,?,?)",[
          ("a","demo","wiki","published","public",None,"임대차 <script>","요약","## 계약\n본문\n## 확인","https://law.go.kr/"),
          ("b","demo","wiki","draft","public",None,"비공개 초안","","비밀",None),
          ("c","other","wiki","published","public",None,"다른 테넌트","","비밀",None),
          ("d","demo","wiki","published","private",None,"비공개","","비밀",None),
          ("e","demo","note","published","public",None,"노트","","비밀",None),
          ("f","demo","wiki","published","public","2026-01-01","삭제","","비밀",None)])
        app=FastAPI()
        index.register(app,lambda:self.db,"demo")
        self.client=TestClient(app)
    def tearDown(self):
        self.client.close()
        self.db.close()
    def test_classification(self):
        self.assertEqual(index.classify("민사소송과 임대차"),("procedure","civil"))
        self.assertEqual(index.classify("임대차"),("property","realestate"))
        self.assertEqual(index.classify("미분류"),("other","other"))
    def test_public_index_and_article(self):
        r=self.client.get("/wiki/index?category=property&sub=realestate")
        self.assertEqual(r.status_code,200)
        self.assertIn("임대차 &lt;script&gt;",r.text)
        self.assertNotIn("비밀",r.text)
        r=self.client.get("/wiki/index/articles/a")
        self.assertIn('href="#section-1"',r.text)
        self.assertNotIn("<script>",r.text)
        for key in "bcdef":
            self.assertEqual(self.client.get("/wiki/index/articles/"+key).status_code,404)
    def test_sitemap_and_invalid_filters(self):
        s=self.client.get("/wiki/index/sitemap.xml").text
        self.assertIn("/wiki/index/articles/a",s)
        self.assertNotIn("/wiki/index/articles/b",s)
        self.assertEqual(self.client.get("/wiki/index?category=bad").status_code,404)
        self.assertEqual(self.client.get("/wiki/index?sub=realestate").status_code,404)
        self.assertEqual(self.client.get("/wiki/index?page=2").status_code,404)

if __name__=="__main__": unittest.main()
