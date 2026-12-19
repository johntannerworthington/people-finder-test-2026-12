# receives Ocean.io's email answers (it only sends them to a web address) and saves them in own/ocean_hook.jsonl
import json,sys,time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
class H(BaseHTTPRequestHandler):
    def do_POST(s):
        b=s.rfile.read(int(s.headers.get('Content-Length') or 0)).decode('utf8','replace')
        open('own/ocean_hook.jsonl','a').write(json.dumps(dict(t=time.time(),path=s.path,body=b))+'\n'); s.send_response(200); s.end_headers(); s.wfile.write(b'ok')
    do_GET=lambda s:(s.send_response(200),s.end_headers(),s.wfile.write(b'ok'))
    log_message=lambda *a:None
ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1])),H).serve_forever()
