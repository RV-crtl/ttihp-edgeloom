"""Real Chromium browser test (separate optional development dependency)."""
import json,shutil,sys,threading
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from workbench import Handler,ThreadingHTTPServer
from bundle import validate

def main():
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    out=ROOT/'test/output';out.mkdir(parents=True,exist_ok=True)
    errors=[]
    try:
        with sync_playwright() as p:
            chrome=shutil.which('google-chrome') or shutil.which('chromium')
            browser=p.chromium.launch(executable_path=chrome,headless=True,args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(f'http://127.0.0.1:{server.server_port}/')
            expect(page.locator('#summary')).to_contain_text('BOUNDED')
            expect(page.locator('#sim')).to_contain_text('"state":"done"')
            expect(page.locator('#bundle')).to_be_enabled()
            with page.expect_download() as d:page.locator('#bundle').click()
            bundle=json.loads(Path(d.value.path()).read_text())
            words,c,_=validate(bundle);assert len(words)==13 and c['budget']==234
            with page.expect_download() as d:page.locator('#hex').click()
            assert Path(d.value.path()).read_text().splitlines()==bundle['words']
            page.screenshot(path=str(out/'workbench-desktop.png'),full_page=True)
            page.locator('#src').fill('invalid mnemonic')
            expect(page.locator('#bundle')).to_be_disabled()
            page.locator('#analyse').click()
            expect(page.locator('#err')).to_contain_text('unknown operation')
            page.locator('#src').fill('a: jmp a')
            page.locator('#analyse').click()
            expect(page.locator('#summary')).to_contain_text('ABSTAIN')
            expect(page.locator('#bundle')).to_be_disabled()
            page.locator('#override').check()
            page.locator('#budget').fill('7')
            page.locator('#allowed').fill('0')
            page.locator('#od').fill('0')
            page.locator('#analyse').click()
            expect(page.locator('#sim')).to_contain_text('"reason":4')
            page.locator('#override').uncheck()
            page.locator('#examples').select_option('uart')
            page.locator('#load').click();page.locator('#analyse').click()
            expect(page.locator('#sim')).to_contain_text('"state":"done"')
            page.set_viewport_size({'width':390,'height':844})
            print('MOBILE_LAYOUT',page.evaluate("""() => ({width: innerWidth, scroll: document.documentElement.scrollWidth, elements:[...document.querySelectorAll('*')].filter(e=>e.getBoundingClientRect().right>innerWidth+1).map(e=>({tag:e.tagName,id:e.id,cls:e.className,right:e.getBoundingClientRect().right,width:e.getBoundingClientRect().width})).slice(0,30)})"""))
            page.screenshot(path=str(out/'workbench-mobile.png'),full_page=True)
            page.wait_for_function('document.documentElement.scrollWidth <= innerWidth', timeout=3000)
            print('MOBILE viewport',page.evaluate('({width:innerWidth,scroll:document.documentElement.scrollWidth})'))
            page.screenshot(path=str(out/'workbench-mobile.png'),full_page=True)
            page.set_viewport_size({'width':320,'height':780})
            page.wait_for_function('document.documentElement.scrollWidth <= innerWidth', timeout=3000)
            assert not errors,errors
            browser.close()
        print('BROWSER PASS: startup, waveform, bundle/HEX downloads, invalid source, abstention, fault override, mobile, zero page errors')
    finally:
        server.shutdown();server.server_close();thread.join()
if __name__=='__main__':main()
