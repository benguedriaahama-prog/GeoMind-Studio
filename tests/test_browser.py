"""Optional automated UI smoke test (requires playwright and Chromium)."""
import subprocess,sys,time,json,urllib.request,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    from playwright.sync_api import sync_playwright
    port=18090;url=f'http://127.0.0.1:{port}'
    proc=subprocess.Popen([sys.executable,str(ROOT/'server.py'),'--port',str(port)],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    try:
        for i in range(50):
            try:
                with urllib.request.urlopen(url+'/api/status',timeout=.4) as r:assert json.load(r)['ai_configured'] in (True,False)
                break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('server not ready')
        with sync_playwright() as p:
            b=p.chromium.launch(headless=True, **({'executable_path':os.environ['CHROMIUM_PATH']} if 'CHROMIUM_PATH' in os.environ else {}))
            page=b.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            page.wait_for_function("document.getElementById('featurecount').textContent === '30'")
            assert page.locator('#rows tr').count()==30
            page.screenshot(path=str(ROOT/'examples'/'district.png'))
            with page.expect_download() as info:page.locator('#export').click()
            file=ROOT/'examples'/'district.geojson'
            info.value.save_as(str(file))
            from collections import Counter
            assert Counter(f['properties']['layer'] for f in json.loads(file.read_text(encoding="utf-8"))['features'])=={'Парк':10,'Школа':5,'Дом':15}
            page.locator('#zoomin').click()
            page.locator('#reset').click()
            page.locator('#kind').select_option('offline');page.locator('#generate').click();page.locator('#source').wait_for()
            page.wait_for_function("document.getElementById('featurecount').textContent === '12'")
            assert page.locator('#rows tr').count()==12
            page.screenshot(path=str(ROOT/'examples'/'interface.png'),full_page=False)
            page.locator('#template').select_option('zones');page.locator('#generate').click()
            page.wait_for_function("document.getElementById('types').textContent.includes('Polygon')")
            assert page.locator('#rows tr').count()==12
            with page.expect_download() as info:page.locator('#export').click()
            dl=info.value;out=ROOT/'examples'/'download_check.geojson';dl.save_as(str(out))
            obj=json.loads(out.read_text(encoding='utf-8'));assert len(obj['features'])==12;assert obj['features'][0]['geometry']['type']=='Polygon'
            page.screenshot(path=str(ROOT/'examples'/'zones_interface.png'),full_page=False)
            page.locator('#kind').select_option('local_ml');page.locator('#prompt').fill('Создай границы зеленых парков около центра');page.locator('#generate').click()
            page.wait_for_function("document.getElementById('source').textContent.includes('ML')")
            assert page.locator('#rows tr').count()==12
            assert 'Polygon' in page.locator('#types').text_content()
            page.screenshot(path=str(ROOT/'examples'/'local_ml_interface.png'),full_page=False)
            page.locator('#kind').select_option('ai');page.locator('#generate').click()
            page.wait_for_function("document.getElementById('message').textContent.includes('Подтвердите')")
            assert not errors,errors
            b.close()
        print('UI smoke test passed: district 10/5/15 + GeoJSON, template + local ML generation, map, list, export, AI consent, no uncaught JavaScript errors.')
    finally:
        proc.terminate();proc.wait(timeout=5)
if __name__=='__main__':main()
