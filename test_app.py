import json
import threading
import unittest
from urllib.request import Request, urlopen

from app import Handler, LocalServer


class ServerTests(unittest.TestCase):
    def test_http_consultation_and_exclusive_port(self):
        with LocalServer(("127.0.0.1", 0), Handler) as server:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                with self.assertRaises(OSError):
                    with LocalServer(server.server_address, Handler):
                        pass
                base = "http://127.0.0.1:" + str(server.server_port)
                with urlopen(base, timeout=5) as response:
                    self.assertIn(b"StartWise", response.read())
                request = Request(base + "/api/consult", data=b"{}",
                                  headers={"Content-Type": "application/json"})
                with urlopen(request, timeout=5) as response:
                    self.assertEqual(json.load(response)["question"]["id"], "brand")
            finally:
                server.shutdown()
                worker.join()
