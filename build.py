import base64,pathlib
F=pathlib.Path('/home/claude/fonts')
def f(pkg,file,name,w):
    d=base64.b64encode((F/f'x_fontsource-{pkg}-6.0.1.tgz/package/files'/file).read_bytes()).decode()
    return f'@font-face{{font-family:"{name}";font-weight:{w};src:url(data:font/woff2;base64,{d}) format("woff2")}}'
css='\n'.join([f('grenze-gotisch','grenze-gotisch-latin-700-normal.woff2','Grenze Gotisch',700),f('alegreya-sans','alegreya-sans-latin-500-normal.woff2','Alegreya Sans',500),f('alegreya-sans','alegreya-sans-latin-700-normal.woff2','Alegreya Sans',700)])
s=pathlib.Path('src.html').read_text().replace('/*FONTS*/',css).replace('/*VER*/',pathlib.Path('VERSION').read_text().strip())
pathlib.Path('Emberpack.html').write_text(s);print(len(s))

import json
v=int(pathlib.Path('VERSION').read_text())
b=json.dumps({'v':v,'html':s}).replace('<','\\u003c')
pathlib.Path('app.html').write_text(pathlib.Path('loader.html').read_text().replace('/*REPO*/','EdoardoNegri/MobileGame').replace('/*BUILT*/null',b))
