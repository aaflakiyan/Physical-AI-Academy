"""Local toy JSON policy server for Lab 08; **not** a foundation model.

Run on a separate terminal: python examples/lab08_policy_server.py
Then: physical-ai-vla --mode local-http --endpoint http://127.0.0.1:8765/predict

To use a real model, replace reference_policy() with model inference AND an
explicit embodiment-specific output conversion. Keep validation in the client.
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from physical_ai_lab.vla_bridge import reference_policy


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != '/predict':
            self.send_error(404)
            return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size < 8192:
                self.send_error(413)
                return
            obs = json.loads(self.rfile.read(size))
            response = json.dumps(reference_policy(obs), allow_nan=False).encode('utf-8')
        except (ValueError, KeyError, TypeError):
            self.send_error(400)
            return
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(response)))
        self.end_headers()
        self.wfile.write(response)


if __name__ == '__main__':
    print('Scripted demonstration gateway only — no pretrained VLA is loaded.')
    ThreadingHTTPServer(('127.0.0.1', 8765), Handler).serve_forever()
