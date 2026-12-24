from http.server import BaseHTTPRequestHandler, HTTPServer

OUT = r"D:\AAA_Courses\实验对比\ykt_slides_urls_raw.json"


class H(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        data = self.rfile.read(n)
        with open(OUT, "wb") as f:
            f.write(data)
        self.send_response(200)
        self._cors()
        self.end_headers()
        self.wfile.write(("OK " + str(len(data))).encode())

    def do_GET(self):
        self.send_response(200)
        self._cors()
        self.end_headers()
        self.wfile.write(b"ALIVE")

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print("receiver listening 127.0.0.1:8765 ->", OUT, flush=True)
    HTTPServer(("127.0.0.1", 8765), H).serve_forever()
