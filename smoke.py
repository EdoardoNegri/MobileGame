"""Fast release gate: the built game loads, starts, runs 90 simulated seconds and saves, with no errors."""
import asyncio,sys
from playwright.async_api import async_playwright
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=await b.new_context(viewport={'width':393,'height':852},has_touch=True,is_mobile=True,offline=True);g=await c.new_page();er=[]
    g.on('pageerror',lambda e:er.append(str(e)))
    await g.goto('file:///home/claude/game/Emberpack.html');await g.wait_for_timeout(300);await g.screenshot(path='smoke.png')
    await g.tap('#play');await g.wait_for_timeout(300)
    r=await g.evaluate("""()=>{let n=0;while(G.t<90&&n++<9000){if(state==='level'){cardAt=-1e9;document.querySelector('#cards .card').onclick();continue}G.p.hp=G.p.mh;step(1/60)}draw();const t=G.t;finish(0);return [t,state,!!localStorage.getItem(KEY)]}""")
    await b.close()
    if er or r[0]<89 or r[1]!='end' or not r[2]: print('SMOKE FAILED',er,r);sys.exit(1)
    print('smoke ok')
asyncio.run(m())
