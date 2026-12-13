"""Run with Python and Playwright Chromium. Pass the offline HTML and example JSON."""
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
        page.wait_for_selector('#pageList button:has-text("Shortcuts")')
        page.click('#preview16')
        page.click('#surface16 button:nth-child(7)')
        assert 'Avg' in page.inner_text('#surface16 button:nth-child(7)')
        page.click('#exit16')
        page.click('#grid button:nth-child(2)')
        page.click('#chooseIcon')
        page.fill('#pinName22','Desktop grid')
        page.click('#pin22')
        page.wait_for_selector('#iconTray small:has-text("Desktop grid")')
        page.click('#symbols .done')
        page.click('#grid button:first-child')
        page.click('#chooseIcon')
        page.click('#saved22')
        page.click('#iconTray button[title="Apply Desktop grid"]')
        assert page.evaluate("tile().icon")== '▦'
        assert not errors,errors
        browser.close()

if __name__=='__main__':
    verify(*map(Path,sys.argv[1:]))
