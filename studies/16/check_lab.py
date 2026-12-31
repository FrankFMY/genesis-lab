"""Optional end-to-end checks for the local HTML. Requires Playwright and Chromium."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

url=Path(__file__).with_name('Genesis-16-Lab.html').resolve().as_uri()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'),headless=True)
    for width in (390,1200):
        p=browser.new_page(viewport={'width':width,'height':900})
        errors=[]
        p.on("pageerror",lambda e: errors.append(str(e)))
        p.on('request',lambda r: errors.append(r.url) if r.url!=url else None)
        p.goto(url)
        def value(k):
            return p.locator('#'+k).inner_text().split()[0].replace(',','.')
        def select(k,i):p.select_option('#'+k,index=i)
        def click(k):p.click('#'+k)
        assert value('pro')=='60.0000' and value('p2')=='56.25000'
        click('go')
        assert '5000' in ''.join(p.inner_text('#n').split())
        select('tape',2)
        click('swap')
        assert value('p2')=='53.12500'
        select('gate',1)
        assert value('p2')=='56.25000'
        select('gate',2)
        assert value('p2')=='50.00000'
        select('tape',0)
        assert value('p2')=='53.12500'
        for i in range(9):
            select('pair',i)
            click('unit')
            if i==3:assert value('pro')=='51.8380'
            if i in (6,7):assert float(value('pro'))<50
            click('bound')
            if i!=8:assert float(value('pro'))>50
            click('wire')
            assert float(value('pro'))==50
            click('wire')
            assert p.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
        select('pair',0)
        select('future',1)
        assert 'меньшему' in p.inner_text('#verdict')
        select('future',2)
        assert 'равны' in p.inner_text('#verdict')
        click('critical')
        assert value('res')=='50.0000'
        assert not errors,errors
        print(width,'px | All cases and interactions passed offline')
        p.close()
    browser.close()
