import json
import tempfile
import unittest
from pathlib import Path
from threading import Thread
from unittest.mock import MagicMock, patch
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from http.server import ThreadingHTTPServer

import lessonforge as lf


class LessonForgeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.patch = patch.object(lf, "DATA", Path(self.temp.name))
        self.patch.start()
        self.addCleanup(self.patch.stop)
        self.addCleanup(self.temp.cleanup)

    def test_demo_build_and_approval(self):
        record = lf.build("", demo=True)
        self.assertTrue(record["demo"])
        self.assertEqual(len(record["lesson"]["questions"]), 3)
        self.assertEqual(lf.events(record["id"])[-1]["stage"], "review")
        with self.assertRaises(ValueError):
            lf.approve(record["id"], "wrong", "Teacher")
        approved = lf.approve(record["id"], record["digest"], "Teacher")
        self.assertEqual(approved["approval"]["reviewer"], "Teacher")
        self.assertIn("Approved by Teacher", lf.exported_page(approved))

    def test_invalid_question_rejected(self):
        lesson = lf.sample_lesson()
        lesson["questions"][0]["answer"] = True
        with self.assertRaises(ValueError):
            lf.validate_lesson(json.dumps(lesson))

    def test_article_parser(self):
        parser = lf.ArticleParser()
        parser.feed("<nav>Menu</nav><p>Water evaporates.</p><script>ignored</script>")
        self.assertEqual(parser.parts, ["Water evaporates."])

    def test_live_pipeline_order(self):
        lesson = lf.sample_lesson()
        calls = []
        with patch.object(lf, "fetch_article", side_effect=lambda u: calls.append("source") or lf.SAMPLE), \
             patch.object(lf, "lesson_code", side_effect=lambda a, l: calls.append("qwen") or "print('lesson')"), \
             patch.object(lf, "run_daytona", side_effect=lambda c: calls.append("daytona") or json.dumps(lesson)), \
             patch.object(lf, "chat", side_effect=lambda *a: calls.append("nosana") or "A friendly explanation."):
            record = lf.build("https://example.org/article")
        self.assertEqual(calls, ["source", "qwen", "daytona", "nosana"])
        self.assertFalse(record["demo"])
        self.assertEqual(record["explanation"], "A friendly explanation.")

    def test_code_fence_extraction(self):
        with patch.object(lf, "chat", return_value="```python\nprint(123)\n```"):
            self.assertEqual(lf.lesson_code("article", "middle school"), "print(123)")

    def test_http_demo_and_approval(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), lf.Handler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        base = f"http://127.0.0.1:{server.server_port}"
        with urlopen(base) as response:
            self.assertIn("LessonForge".lower(), response.read().decode().lower())
        record = lf.build("", demo=True)
        with urlopen(base + "/lesson/" + record["id"]) as response:
            page = response.read().decode()
            self.assertIn("Knowledge check", page)
            self.assertIn("Approve this lesson", page)
        data = urlencode({"id": record["id"], "digest": record["digest"], "reviewer": "Teacher"}).encode()
        with urlopen(Request(base + "/approve", data=data)) as response:
            self.assertIn("Approved by Teacher", response.read().decode())
        with urlopen(base + "/export/" + record["id"]) as response:
            self.assertIn("The water cycle", response.read().decode())

    def test_review_handoff(self):
        record = lf.build("", demo=True)
        text = lf.review_text(record)
        self.assertIn(record["digest"], text)
        self.assertIn("Teacher approval required", text)


if __name__ == "__main__":
    unittest.main()
