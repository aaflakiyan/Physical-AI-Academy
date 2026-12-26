"""Run the CPU workshops in a real browser against a local Uvicorn server.
Optional Playwright dependency; no remote web pages or model downloads.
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
    def open_lab(number):
        page.goto(f'{base}/lab{number}')
    def run(button='#run',result='#results'):
        page.locator(button).click()
        page.locator(result).wait_for(state='visible',timeout=120000)
    def rejected(button,fragment):
        page.locator(button).click()
        page.locator('#status').filter(has_text=fragment).wait_for(timeout=120000)
    open_lab(10);run();assert page.locator('#metrics tr').count()==2
    assert 'State unchanged: true' in page.locator('#rejection').inner_text()
    page.locator('#mode').select_option('hold')
    page.locator('#sample').evaluate('(el)=>{el.value=el.max;el.dispatchEvent(new Event("input"))}')
    assert json.loads(page.locator('#packet').text_content())['observation']['time_s']>0
    with page.expect_download() as info:page.locator('#download').click()
    r=json.loads(info.value.path().read_text());assert r['comparisons']['reference']['success'] and not r['comparisons']['hold']['success']
    print('Lab 10 browser PASS',r['comparisons']['reference']['final_error_m'])
    open_lab(11);page.locator('[name=train_episodes]').fill('5');page.locator('[name=episodes]').fill('2');run();assert 'RMSE' in page.locator('#prediction').inner_text();print('Lab 11 browser PASS')
    open_lab(12);run('#execute');assert 'Task success: true' in page.locator('#facts').inner_text();page.locator('[name=task]').select_option('sort_only');rejected('#execute','Plan rejected');print('Lab 12 browser PASS')
    open_lab(13);run();assert json.loads(page.locator('#raw').text_content())['success'];page.locator('#scenario').select_option('wrong');run();r=json.loads(page.locator('#raw').text_content());assert not r['execution_authorised'] and not r['trace'];print('Lab 13 browser PASS')
    open_lab(14);run();assert len(json.loads(page.locator('#raw').text_content())['trace'])==120;page.locator('#scenario').select_option('deadman_off');run();assert all(t['held'] for t in json.loads(page.locator('#raw').text_content())['trace']);page.locator('#scenario').select_option('stale');rejected('#run','Stale/disconnected');print('Lab 14 browser PASS')
    open_lab(15);run();assert not json.loads(page.locator('#raw').text_content())['headset_verified'];page.locator('#invalid').check();rejected('#run','quaternion');print('Lab 15 browser PASS')
    page.goto(base+'/capstone');run(result='#result');r=json.loads(page.locator('#data').text_content());assert r['success'] and r['same_robot_state_across_handoffs'];print('Capstone browser PASS')
    assert not errors, errors
    browser.close()
