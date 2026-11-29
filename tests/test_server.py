import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from tws_model_library import Inventory
from tws_model_library.server import handler_for


class ReadOnlyServerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.database = Path(self.temp.name) / "inventory.sqlite"
        models = Path(self.temp.name) / "models"
        models.mkdir()
        inv = Inventory(self.database)
        inv.add_root(models, "Temp models")
        inv.close()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), handler_for(self.database))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def request(self, path, *, method="GET"):
        url = f"http://127.0.0.1:{self.server.server_port}{path}"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method=method), timeout=3) as response:
                return response.status, json.load(response)
        except urllib.error.HTTPError as exc:
            return exc.code, json.load(exc)

    def test_read_endpoints(self):
        self.assertEqual(self.request("/api/v1/health")[1]["read_only"], True)
        self.assertEqual(len(self.request("/api/v1/roots")[1]), 1)
        self.assertEqual(self.request("/api/v1/artifacts")[1], [])
        self.assertEqual(self.request("/api/v1/duplicates")[1], [])
        self.assertEqual(self.request("/api/v1/model-sets")[1], [])
        self.assertEqual(self.request("/api/v1/source-claims")[1], [])
        self.assertEqual(self.request("/api/v1/revision-observations")[1], [])

    def test_post_refused(self):
        self.assertEqual(self.request("/api/v1/roots", method="POST")[0], 405)

    def test_unknown_path(self):
        self.assertEqual(self.request("/api/v1/not-real")[0], 404)


if __name__ == "__main__":
    unittest.main()
