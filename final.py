import asyncio,zipfile
from playwright.async_api import async_playwright
open('from_apk.html','wb').write(zipfile.ZipFile('Emberpack.apk').read('assets/index.html'))
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for w,h in((360,640),(412,915)):
      c=await b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True,offline=True);g=await c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)))
      await g.goto('file:///home/claude/game/from_apk.html');await g.wait_for_timeout(500);await g.screenshot(path=f'f{w}.png')
      over=await g.evaluate("()=>[...document.querySelectorAll('.scr')].map(s=>{const o=s.className;s.classList.add('on');const r=[s.id,s.scrollHeight>innerHeight+1];s.className=o;return r})")
      await g.tap('#play');await g.wait_for_timeout(1500);t=await g.evaluate("()=>[state,G.t]");await g.evaluate("()=>window.dispatchEvent(new Event('blur'))")
      print(w,h,er,over,t,await g.evaluate("()=>state"))
    await b.close()
asyncio.run(m())
