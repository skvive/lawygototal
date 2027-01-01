import unittest
from unittest.mock import patch
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
import legal_wiki_staff_index as staff

class StaffIndexTest(unittest.TestCase):
    def setUp(self):
        self.user = {"tenant": "demo", "role": "editor"}
        def current_user():
            if self.user is None:
                raise HTTPException(401, "로그인이 필요합니다.")
            return self.user
        self.app = FastAPI()
        staff.register(self.app, current_user)
        self.client = TestClient(self.app)
        self.rows = [
            {"id": "7", "title": "임대차 계약", "source_status": "draft", "has_proposal": True},
            {"id": "8", "title": "소득세 과세", "source_status": "published", "has_proposal": False},
        ]

    def test_auth_before_data_access(self):
        with patch.object(staff, "fetch_titles") as fetch:
            self.user = None
            unauthorized = self.client.get("/api/staff/wiki-index")
            self.assertEqual(unauthorized.status_code, 401)
            self.assertIn("no-store", unauthorized.headers["cache-control"])
            self.user = {"tenant": "demo", "role": "viewer"}
            self.assertEqual(self.client.get("/api/staff/wiki-index/7").status_code, 403)
            fetch.assert_not_called()

    def test_scoped_search_and_no_cache(self):
        with patch.object(staff, "fetch_titles", return_value=self.rows) as fetch:
            r = self.client.get("/api/staff/wiki-index", params={"category": "tax", "q": "소득세"})
            self.assertEqual(r.status_code, 200)
            self.assertEqual(r.json()["total"], 1)
            self.assertEqual(r.json()["items"][0]["id"], "8")
            self.assertIn("no-store", r.headers["cache-control"])
            fetch.assert_called_once_with("demo")

    def test_invalid_filters_and_detail(self):
        with patch.object(staff, "fetch_titles", return_value=self.rows):
            self.assertEqual(self.client.get("/api/staff/wiki-index?category=bad").status_code, 404)
            self.assertEqual(self.client.get("/api/staff/wiki-index?sub=tax").status_code, 404)
            self.assertEqual(self.client.get("/api/staff/wiki-index/7").json()["title"], "임대차 계약")
            self.assertEqual(self.client.get("/api/staff/wiki-index/999").status_code, 404)

if __name__ == "__main__":
    unittest.main()
