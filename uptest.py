import asyncio
from playwright.async_api import async_playwright
SHA='a'*40; good=open('Emberpack.html').read()
def ver(n): return good.replace('id="ver">v'+open('VERSION').read().strip(),f'id="ver">v{n}')
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=await b.new_context(viewport={'width':393,'height':852},has_touch=True,is_mobile=True);g=await c.new_page()
    st=dict(mode='off',v=0,html='');log=[]
    async def h(r):
      u=r.request.url;log.append(u.split('/')[-1][:12])
      if st['mode']=='off': return await r.abort()
      if st['mode']=='hang': return
      H={'access-control-allow-origin':'*'}
      if 'api.github' in u: return await (r.fulfill(status=403,headers=H) if st['mode']=='limited' else r.fulfill(body=SHA,headers=H))
      if st['mode']=='missing': return await r.fulfill(status=404,headers=H)
      assert ('/main/' if st['mode']=='limited' else SHA) in u,u
      await r.fulfill(body=str(st['v']) if u.endswith('VERSION') else st['html'],headers=H)
    await c.route('https://**/*',h)
    async def t(name,wait=1200,**k):
      st.update(k);log.clear();await g.goto('file:///home/claude/game/app.html');await g.wait_for_timeout(wait)
      print(name,'->',await g.evaluate("()=>{const e=document.getElementById('ver');return [e&&e.textContent,typeof state!=='undefined'&&state,typeof sv!=='undefined'&&sv.embers]}"),log)
    await t('offline',mode='off')
    await g.evaluate("()=>{sv.embers=77;save()}")
    await t('repo not there yet',mode='missing')
    await t('new v8',mode='on',v=8,html=ver(8))
    await g.tap('#play');await g.wait_for_timeout(400);print('  plays',await g.evaluate("()=>[state,G.t>0]"))
    await t('offline after v8',mode='off')
    await t('rate limited, v9',mode='limited',v=9,html=ver(9))
    await t('slow network',mode='hang',wait=4800)
    await t('truncated v10',mode='on',v=10,html=ver(10)[:5000])
    await t('broken v11',mode='on',v=11,html=ver(11).replace('title();requestAnimationFrame(loop);','nope();'),wait=2500)
    await t('fixed v12',mode='on',v=12,html=ver(12))
    await b.close()
asyncio.run(m())
