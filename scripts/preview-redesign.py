from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
import os,json,argparse
root=Path(__file__).resolve().parents[1]
os.chdir(root)
routes=json.loads((root/'vercel.json').read_text())
mapping={r['source']:r['destination'] for r in routes['rewrites']}
class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        path=self.path.split('?')[0]
        if path=='/':self.path='/de/index.html'
        elif path in mapping:self.path=mapping[path]
        super().do_GET()
parser=argparse.ArgumentParser();parser.add_argument('--host',default='0.0.0.0');parser.add_argument('--port',type=int,default=int(os.environ.get('PORT','3000')));parser.add_argument('--strictPort',action='store_true');args=parser.parse_args()
ThreadingHTTPServer((args.host,args.port),Handler).serve_forever()
