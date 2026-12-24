import os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app import create_app, valid_url


class ShortenerTests(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "t.db")
        self.client = create_app(self.path).test_client()

    def test_create_and_redirect(self):
        r = self.client.post("/api/shorten", json={"url": "https://example.com/page"})
        self.assertEqual(r.status_code, 201)
        resp = self.client.get("/" + r.get_json()["code"])
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.headers["Location"], "https://example.com/page")

    def test_click_counter(self):
        self.client.post("/api/shorten", json={"url": "https://example.com", "custom_code": "abc"})
        for _ in range(2):
            self.client.get("/abc")
        self.assertEqual(self.client.get("/api/stats/abc").get_json()["clicks"], 2)

    def test_duplicate_custom_code_conflict(self):
        self.client.post("/api/shorten", json={"url": "https://a.com", "custom_code": "abc"})
        r = self.client.post("/api/shorten", json={"url": "https://b.com", "custom_code": "abc"})
        self.assertEqual(r.status_code, 409)

    def test_rejects_bad_input(self):
        for bad in ("", "ftp://x.com", "javascript:alert(1)", "not a url"):
            self.assertEqual(self.client.post("/api/shorten", json={"url": bad}).status_code, 400)
        self.assertEqual(self.client.post("/api/shorten", json={"url": "https://x.com", "custom_code": "api"}).status_code, 400)

    def test_unknown_code_404(self):
        self.assertEqual(self.client.get("/nope").status_code, 404)

    def test_valid_url_helper(self):
        self.assertTrue(valid_url("http://localhost:5000/x"))
        self.assertFalse(valid_url("http://"))


if __name__ == "__main__":
    unittest.main()
