"""Real-browser acceptance for Labs 01–08, using a local real MuJoCo server.
Requires Playwright, Chromium, and a native renderer (e.g. EGL or OSMesa).
"""
import argparse
import json
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser()
parser.add_argument('--base-url',default='http://127.0.0.1:8000')
parser.add_argument('--chromium',default=None)
args=parser.parse_args()
base=args.base_url.rstrip('/')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=args.chromium)
    page=browser.new_page(accept_downloads=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    def open_lab(path):page.goto(base+path)
    def wait_text(selector,fragment):page.locator(selector).filter(has_text=fragment).wait_for(timeout=120000)
    def click(selector):page.locator(selector).click()
    open_lab('/');wait_text('#engine-badge','MuJoCo ready');page.locator('#real-camera-label').wait_for();click('#step');page.wait_for_function("parseFloat(document.querySelector('#metric-time').textContent)>0");print('Lab 01 browser PASS')
    open_lab('/lab02');wait_text('#engine-badge','MuJoCo ready');click('#rgb-capture');page.locator('#rgb-photo').wait_for();wait_text('#rgb-status','Detected');print('Lab 02 browser PASS',page.locator('#rgb-error').inner_text())
    open_lab('/lab03');wait_text('#engine-badge','MuJoCo ready');page.locator('#real-camera-label').wait_for();click('#plan');wait_text('#action-message','Plan ready');click('#step');page.wait_for_function("parseFloat(document.querySelector('#metric-time').textContent)>0");print('Lab 03 browser PASS')
    open_lab('/lab04');click('#train');page.wait_for_function("!document.querySelector('#mae').textContent.includes('—') && document.querySelector('#mae').textContent.includes('rad/s')");click('#rollout');wait_text('#rollout-status','Trials completed');assert page.locator('#rollout-results tr').count()==3;print('Lab 04 browser PASS')
    open_lab('/lab05');click('#compare');wait_text('#compare-status','Comparison complete');assert page.locator('#compare-results tr').count()==3;print('Lab 05 browser PASS')
    open_lab('/lab06');click('#record');wait_text('#status','Recording validated');click('#replay');wait_text('#status','Replay agrees');click('#bad-time');wait_text('#control-result','Correctly rejected');click('#frame');wait_text('#frame-status','Native MuJoCo RGB');page.locator('#native-frame').wait_for();print('Lab 06 browser PASS')
    open_lab('/lab07');page.locator('#episodes').fill('40');page.locator('#evalCount').fill('4');click('#train');wait_text('#status','Trained for 40');click('#roll');wait_text('#rollStatus','Measured physics traces');assert page.locator('#rollResults tr').count()==4;click('#frame');wait_text('#frameStatus','Native replay');print('Lab 07 browser PASS')
    open_lab('/lab08');page.locator('#fault').select_option('unit');click('#validate');wait_text('#validResult','Rejected');click('#chunkRun');wait_text('#chunkStatus','Measured results');r=json.loads(page.locator('#chunkTrace').text_content());assert len(r['runs'])>=2;print('Lab 08 browser PASS')
    assert not errors,errors
    browser.close()
