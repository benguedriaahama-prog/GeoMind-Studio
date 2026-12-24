"""Integration test against a real local HTTP server; never calls external LLM."""
import subprocess,sys,time,json,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    port=18091;url=f'http://127.0.0.1:{port}';p=subprocess.Popen([sys.executable,str(ROOT/'server.py'),'--port',str(port)],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    def get(path):
        with urllib.request.urlopen(url+path,timeout=2) as r:return r.status,r.read()
    def post(data):
        req=urllib.request.Request(url+'/api/generate',json.dumps(data).encode(),{'Content-Type':'application/json'},method='POST')
        try:
            with urllib.request.urlopen(req,timeout=3) as r:return r.status,json.load(r)
        except urllib.error.HTTPError as e:return e.code,json.load(e)
    try:
        for i in range(60):
            try:get('/api/status');break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('server not ready')
        for path in ('/','/style.css','/app.js','/api/status'):
            status,content=get(path);assert status==200 and len(content)>5
        base=dict(kind='offline',count=12,lat=59.94,lon=30.31,seed=42,template='transport')
        for template,geom in [('transport','Point'),('roads','LineString'),('zones','Polygon')]:
            status,result=post(dict(base,template=template));assert status==200
            assert result['summary']['feature_count']==12 and result['model']['features'][0]['geometry']['type']==geom
        status,result=post(dict(base,kind='local_ml',prompt='Создай границы зеленых парков около центра'));assert status==200
        assert result['model']['model_info']['intent']=='zones' and result['model']['features'][0]['geometry']['type']=='Polygon'
        (ROOT/'examples'/'local_ml.geojson').write_text(json.dumps(result['model'],ensure_ascii=False,indent=2),encoding='utf-8')
        status,result=post(dict(base,count=0));assert status==400
        status,result=post(dict(base,kind='ai',prompt='test',consent=False));assert status==400 and 'Подтвердите' in result['error']
        print('HTTP smoke: 4 GET endpoints, 3 templates + local ML generation, invalid count and AI-consent rejection — PASS.')
    finally:p.terminate();p.wait(timeout=5)
if __name__=='__main__':main()
