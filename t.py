import asyncio,sys,json
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=await b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True)
    g=await c.new_page();errs=[]
    g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:m.type=='error' and errs.append(m.text))
    await g.goto('file:///home/claude/game/Emberpack.html');await g.wait_for_timeout(900)
    await g.screenshot(path='s1.png')
    await g.tap('#play');await g.wait_for_timeout(1500);await g.screenshot(path='s2.png')
    print('errs',errs)
    bot=open('bot.js.txt').read()
    if 'sim' in sys.argv:
      P=dict(vigor=5,fangs=5,stride=3,luck=3,revive=1)
      for nm,sk,pk in [('good',dict(react=.12,care=70,noise=.3),{}),('casual',dict(react=.35,care=55,noise=1.5),{}),('good+halfcamp',dict(react=.12,care=70,noise=.3),dict(vigor=3,fangs=2,stride=1)),('good+camp',dict(react=.12,care=70,noise=.3),P)]:
        for i in range(8):
          await g.reload();await g.evaluate('p=>{sv.perks=p}',pk);r=await g.evaluate(bot,sk);print(nm,r['t'],'lv',r['lv'],'k',r['kills'],'won',r['won'],'boss',r['boss'],'emb',r['emb'],r['log'])
    # visual states
    await g.reload();await g.evaluate("()=>{sv.embers=140;sv.kin={fox:1,owl:1};sv.perks={vigor:2,revive:1};}")
    await g.tap('#tocamp');await g.wait_for_timeout(300);await g.screenshot(path='v1.png')
    await g.tap('#campx');await g.tap('#play');await g.evaluate("()=>{for(const k of ['fox','owl','bear','moth','owl','moth','bear','lantern','feet'])add(k);G.t=170;G.nextE=175;G.nextS=172;G.lv=11;G.need=60;G.p.hp=70}")
    async def alive(ms):
      for _ in range(ms//200):
        await g.wait_for_timeout(200);await g.evaluate("()=>{G.p.hp=max(G.p.hp,60);if(state==='level'){G.pend=0;state='play';show('')}}")
    await alive(6000);await g.screenshot(path='v2.png')
    await g.evaluate("()=>{state='play';G.pend=1;G.up.fox=4;step(.016)}");await g.wait_for_timeout(300)
    await g.evaluate("()=>cards(['fox','flare','bear'])");await g.wait_for_timeout(200);await g.screenshot(path='v3.png')
    await g.wait_for_timeout(300);await g.tap('#cards .card');await g.evaluate("()=>{state='play';show('');G.t=300.1}")
    await alive(5400);await g.evaluate("()=>{if(G.boss){G.boss.st='aim';G.boss.tm=.8}}");await g.wait_for_timeout(250);await g.screenshot(path='v4.png')
    await g.tap('#pz');await g.wait_for_timeout(200);await g.screenshot(path='v5.png');await g.tap('#resume')
    await g.evaluate("()=>{state='play';if(G.boss)hurt(G.boss,1e6)}");await g.wait_for_timeout(4200);await g.screenshot(path='v6.png')
    print('state',await g.evaluate("()=>[state,G.won,sv.embers,localStorage.getItem(KEY)]"))
    await g.tap('#stay');await g.wait_for_timeout(500);print(await g.evaluate("()=>state"))
    # real touch drag
    await g.evaluate("()=>{title();begin()}");cdp=await c.new_cdp_session(g)
    await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':200,'y':600}]})
    for i in range(12): await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':200+i*7,'y':600}]});await g.wait_for_timeout(40)
    print('drag x',await g.evaluate("()=>[G.p.x,G.p.y,joy.on]"));await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});print('released',await g.evaluate("()=>joy.on"))
    print('errs',errs);await b.close()
asyncio.run(main())
