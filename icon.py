import asyncio,base64
from playwright.async_api import async_playwright
JS='''()=>{const mk=(n,bg,fg,s)=>{const c=document.createElement("canvas");c.width=c.height=n;const g=c.getContext("2d");
 if(bg){g.fillStyle="#12211f";g.fillRect(0,0,n,n);const a=g.createRadialGradient(n/2,n*.52,0,n/2,n*.52,n*.52);a.addColorStop(0,"#ffb35a");a.addColorStop(.35,"#a8642f");a.addColorStop(.75,"#2b352a");a.addColorStop(1,"#12211f");g.fillStyle=a;g.fillRect(0,0,n,n)}
 if(fg){const im=IMG.fox,w=n*s,h=w*im.h/im.w;g.drawImage(im,(n-w)/2,(n-h)/2-n*.01,w,h)}return c.toDataURL().split(",")[1]};
 return {bg:mk(432,1,0),fg:mk(432,0,1,.54),full:mk(192,1,1,.8)}}'''
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);g=await b.new_page()
    await g.goto('file:///home/claude/game/icon_src.html');r=await g.evaluate(JS)
    for k,v in r.items(): open(f'ic_{k}.png','wb').write(base64.b64decode(v))
    await b.close()
asyncio.run(m())
