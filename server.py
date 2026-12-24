from district import district
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import json,os, argparse
from geomodel import generate_offline,generate_ai,model_summary,ValidationError
from local_ml import generate_local_ai

ROOT=Path(__file__).parent/'static'
class Handler(BaseHTTPRequestHandler):
    def json_response(self,status,data):
        b=json.dumps(data,ensure_ascii=False,allow_nan=False).encode('utf-8')
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        if self.path=='/api/status':return self.json_response(200,{'ai_configured':bool(os.environ.get('OPENROUTER_API_KEY') and os.environ.get('OPENROUTER_MODEL')),'local_ml_available':True})
        static={'/':('index.html','text/html'),'/app.js':('app.js','application/javascript'),'/style.css':('style.css','text/css')}
        if self.path not in static:return self.send_error(404)
        name,mime=static[self.path];b=(ROOT/name).read_bytes();self.send_response(200);self.send_header('Content-Type',mime+'; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_POST(self):
        if self.path!='/api/generate':return self.send_error(404)
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=12000:raise ValidationError('Некорректный размер запроса')
            d=json.loads(self.rfile.read(n));kind=d.get('kind','offline')
            if kind=='offline': obj=generate_offline(d['template'],d['count'],d['lat'],d['lon'],d['seed'])
            elif kind=='district': obj=district(d['prompt'],d['lat'],d['lon'],d['seed'])
            elif kind=='local_ml': obj=generate_local_ai(d['prompt'],d['count'],d['lat'],d['lon'],d['seed'])
            elif kind=='ai':
                if d.get('consent') is not True:raise ValidationError('Подтвердите отправку описания провайдеру.')
                obj=generate_ai(d['prompt'],d['count'],d['lat'],d['lon'])
            else:raise ValidationError('Неизвестный режим')
            self.json_response(200,{'model':obj,'summary':model_summary(obj),'kind':kind})
        except (ValidationError,ValueError,TypeError,KeyError,AttributeError) as e:self.json_response(400,{'error':str(e)})
        except Exception:self.json_response(500,{'error':'Ошибка сервера'})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8090);p.add_argument('--host',default='127.0.0.1');args=p.parse_args()
    print(f'GeoMind Studio: http://127.0.0.1:{args.port}',flush=True)
    ThreadingHTTPServer((args.host,args.port),Handler).serve_forever()
