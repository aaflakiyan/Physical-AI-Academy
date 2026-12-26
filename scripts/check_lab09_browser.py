"""Optional actual browser test; run a local Academy server first.
Requires Playwright and a usable Chromium installation. No simulator mock.
"""
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('--base-url',default='http://127.0.0.1:8000')
parser.add_argument('--chromium',default=None)
args=parser.parse_args()
from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=args.chromium)
    page=browser.new_page(accept_downloads=True)
    errors=[]
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(args.base_url.rstrip('/')+'/lab09')
    page.locator('#training').fill('200')
    page.locator('#episodes').fill('4')
    page.locator('#run').click()
    page.locator('#metrics tbody tr').nth(3).wait_for(timeout=120000)
    assert page.locator('#status').inner_text().startswith('Direct/HTTP matching traces: 4/4')
    assert page.locator('#plot polyline').count()==4
    page.locator('#episode').select_option('3')
    assert len(json.loads(page.locator('#trace').text_content()))==4
    with page.expect_download() as info: page.locator('#download').click()
    report=json.loads(info.value.path().read_text())
    assert report['direct_http_trace_equal']==[True]*4
    assert not errors,errors
    print('LAB 09 CHROMIUM PASS:',page.locator('#status').inner_text())
    for name,v in report['comparisons'].items():print(name,v['success_rate'],v['mean_final_error_m'],v['mean_inference_ms'],v['p95_inference_ms'])
    browser.close()
