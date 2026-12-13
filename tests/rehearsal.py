"""Run with Python and Playwright Chromium. Pass the offline HTML and 2.1 workspace JSON."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

def verify(editor,workspace):
    with sync_playwright() as api:
        browser=api.chromium.launch()
        page=browser.new_page()
        page.on('dialog',lambda d:d.accept())
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        url='http://127.0.0.1:9914/'
        page.route(url,lambda route:route.fulfill(path=editor,content_type='text/html'))
        page.goto(url)
        page.context.set_offline(True)
        page.wait_for_selector('#grid button')
        page.set_input_files('#restore',workspace)
        page.wait_for_selector('#pageList button:has-text("Notepad")')
        page.click('#jump15')
        page.select_option('#macro','Copy entire note')
        assert page.is_checked('#guard21')
        page.click('#try21')
        assert 'Complete · 2 actions' in page.inner_text('#summary21')
        page.fill('#next21','chrome.exe')
        page.fill('#after21','2')
        assert 'Stopped · 1 action' in page.inner_text('#summary21')
        page.fill('#active21','chrome.exe')
        assert 'Stopped · 0 actions' in page.inner_text('#summary21')
        assert not errors,errors
        browser.close()

if __name__=='__main__':
    verify(*map(Path,sys.argv[1:]))
