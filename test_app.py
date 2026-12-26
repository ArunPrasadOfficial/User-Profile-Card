import os
import tempfile
import unittest


from app import app, init_db


class AppTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        app.config["DATABASE"] = os.path.join(self.tmp.name, "test.db")
        init_db()
        self.client = app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def test_page_and_assets(self):
        for url in ("/", "/static/style.css", "/static/script.js"):
            with self.client.get(url) as response:
                self.assertEqual(response.status_code, 200)


    def test_profile(self):
        good = {"name": "Asha", "bio": "Student", "image_url": "https://example.com/a.png"}
        self.assertEqual(self.client.post("/profile", json=good).status_code, 201)
        for field, value in (("name", ""), ("bio", "x" * 201), ("bio", None),
                             ("image_url", "http://example.com/a.png"),
                             ("image_url", "javascript:alert(1)"), ("image_url", "https://")):
            response = self.client.post("/profile", json={**good, field: value})
            self.assertEqual(response.status_code, 400)
            self.assertIn(field, response.json["fields"])
        self.assertEqual(self.client.post("/profile", json=[1]).status_code, 400)


if __name__ == "__main__":
    unittest.main()
