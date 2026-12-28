import struct,hashlib,zlib,zipfile,io
from cryptography import x509
from cryptography.hazmat.primitives import serialization as ser,hashes
from cryptography.hazmat.primitives.asymmetric import padding
P=struct.pack
PKG='org.emberpack.game'; CLS='Lorg/emberpack/game/Main;'
def pad(b,n=4): return b+b'\0'*(-len(b)%n)
# ---- string pool (UTF-16)
def pool(ss):
    d=b'';off=[]
    for s in ss: off.append(len(d)); e=s.encode('utf-16le'); d+=P('<H',len(s))+e+b'\0\0'
    d=pad(d); st=28+4*len(ss)
    return P('<HHIIIIII',1,28,st+len(d),len(ss),0,0,st,0)+b''.join(P('<I',o) for o in off)+d
# ---- binary xml
NS='http://schemas.android.com/apk/res/android'
A=dict(theme=0x01010000,label=0x01010001,icon=0x01010002,name=0x01010003,hasCode=0x0101000c,exported=0x01010010,screenOrientation=0x0101001e,configChanges=0x0101001f,drawable=0x01010199,minSdkVersion=0x0101020c,versionCode=0x0101021b,versionName=0x0101021c,targetSdkVersion=0x01010270,allowBackup=0x01010280,isGame=0x010103f4,resizeableActivity=0x010104f6)
def axml(root):
    attrs=set();strs=[]
    def w(n):
        for k,(t,v) in n[1].items():
            if k in A: attrs.add(k)
            else: strs.append(k)
            if t=='s': strs.append(v)
        strs.append(n[0]); [w(c) for c in n[2]]
    w(root); an=sorted(attrs,key=A.get); S=an+[s for s in dict.fromkeys(['android',NS]+strs)]
    ix={}
    for i,s in enumerate(S):
        if i<len(an): ix['@'+s]=i
        else: ix[s]=i
    N=0xffffffff; out=b''
    node=lambda t,b:P('<HHIII',t,16,16+len(b),1,N)+b
    def em(n):
        nonlocal out
        at=b''
        for k,(t,v) in sorted(n[1].items(),key=lambda q:A.get(q[0],1<<40)):
            nm=ix['@'+k] if k in A else ix[k]; raw=N
            ty,da={'s':(3,None),'r':(1,v),'i':(0x10,v),'x':(0x11,v),'b':(0x12,N if v else 0)}[t]
            if t=='s': raw=da=ix[v]
            at+=P('<IIIHBBI',ix[NS] if k in A else N,nm,raw,8,0,ty,da)
        out+=node(0x102,P('<IIHHHHHH',N,ix[n[0]],20,20,len(n[1]),0,0,0)+at)
        for c in n[2]: em(c)
        out+=node(0x103,P('<II',N,ix[n[0]]))
    out+=node(0x100,P('<II',ix['android'],ix[NS])); em(root); out+=node(0x101,P('<II',ix['android'],ix[NS]))
    rm=P('<HHI',0x180,8,8+4*len(an))+b''.join(P('<I',A[a]) for a in an)
    body=pool(S)+rm+out
    return P('<HHI',3,8,8+len(body))+body
R_ICON,R_BG,R_FG=0x7f010000,0x7f020000,0x7f020001
man=('manifest',{'versionCode':('i',int(open('VERSION').read())),'versionName':('s',open('VERSION').read().strip()),'package':('s',PKG)},[
 ('uses-sdk',{'minSdkVersion':('i',24),'targetSdkVersion':('i',34)},[]),
 ('uses-permission',{'name':('s','android.permission.INTERNET')},[]),
 ('uses-permission',{'name':('s','android.permission.VIBRATE')},[]),
 ('application',{'label':('s','Emberpack'),'icon':('r',R_ICON),'theme':('r',0x0103000a),'hasCode':('b',1),'allowBackup':('b',1),'isGame':('b',1)},[
  ('activity',{'name':('s',PKG+'.Main'),'exported':('b',1),'screenOrientation':('i',1),'configChanges':('x',0x40003ff7)},[
   ('intent-filter',{},[('action',{'name':('s','android.intent.action.MAIN')},[]),('category',{'name':('s','android.intent.category.LAUNCHER')},[])])])])])
adaptive=('adaptive-icon',{},[('background',{'drawable':('r',R_BG)},[]),('foreground',{'drawable':('r',R_FG)},[])])
# ---- resources.arsc
def arsc():
    files=['res/ic_full.png','res/ic.xml','res/ic_bg.png','res/ic_fg.png']; keys=['ic','bg','fg']
    def spec(t,n): return P('<HHIBBHI',0x202,16,16+4*n,t,0,0,n)+P('<I',0x500 if t==1 else 0)*n
    def typ(t,ents,dens,sdk):
        cfg=bytearray(64);cfg[0:4]=P('<I',64);cfg[14:16]=P('<H',dens);cfg[24:26]=P('<H',sdk)
        off=b'';d=b''
        for k,f in ents: off+=P('<I',len(d)); d+=P('<HHIHBBI',8,0,k,8,0,3,f)
        return P('<HHIBBHII',0x201,84,84+len(off)+len(d),t,0,0,len(ents),84+len(off))+bytes(cfg)+off+d
    tp=pool(['mipmap','drawable']);kp=pool(keys)
    body=tp+kp+spec(1,1)+typ(1,[(0,0)],640,4)+typ(1,[(0,1)],0xfffe,26)+spec(2,2)+typ(2,[(1,2),(2,3)],640,4)
    nm=PKG.encode('utf-16le').ljust(256,b'\0')
    pk=P('<HHII',0x200,288,288+len(body),0x7f)+nm+P('<IIIII',288,2,288+len(tp),3,0)+body
    b=pool(files)+pk
    return P('<HHII',2,12,12+len(b),1)+b
# ---- classes.dex
def dex():
    ACT,WV,VW,CT,BU,WS,ST='Landroid/app/Activity;','Landroid/webkit/WebView;','Landroid/view/View;','Landroid/content/Context;','Landroid/os/Bundle;','Landroid/webkit/WebSettings;','Ljava/lang/String;'
    m=lambda c,n,r,*a:(c,n,r,a)
    M=dict(ainit=m(ACT,'<init>','V'),acreate=m(ACT,'onCreate','V',BU),setcv=m(ACT,'setContentView','V',VW),back=m(ACT,'moveTaskToBack','Z','Z'),
      winit=m(WV,'<init>','V',CT),bg=m(WV,'setBackgroundColor','V','I'),keep=m(WV,'setKeepScreenOn','V','Z'),sysui=m(WV,'setSystemUiVisibility','V','I'),sett=m(WV,'getSettings',WS),load=m(WV,'loadUrl','V',ST),
      js=m(WS,'setJavaScriptEnabled','V','Z'),dom=m(WS,'setDomStorageEnabled','V','Z'),zoom=m(WS,'setTextZoom','V','I'),
      init=m(CLS,'<init>','V'),create=m(CLS,'onCreate','V',BU),bk=m(CLS,'onBackPressed','V'))
    URL='file:///android_asset/index.html'
    sh=lambda q:''.join('L' if t[0] in 'L[' else t for t in (q[2],)+q[3])
    types=sorted({t for q in M.values() for t in (q[0],q[2])+q[3]})
    strs=sorted({*types,URL,*(q[1] for q in M.values()),*(sh(q) for q in M.values())})
    si={s:i for i,s in enumerate(strs)};ti={t:i for i,t in enumerate(types)}
    protos=sorted({(q[2],q[3]) for q in M.values()},key=lambda p:(ti[p[0]],[ti[a] for a in p[1]]));pi={p:i for i,p in enumerate(protos)}
    ms=sorted(M.values(),key=lambda q:(ti[q[0]],si[q[1]],pi[(q[2],q[3])]));mi={q:i for i,q in enumerate(ms)}
    def inv(op,k,*r): r=list(r)+[0]*(4-len(r)); n=len(M[k][3])+1; return [op|(n<<12),mi[M[k]],r[0]|r[1]<<4|r[2]<<8|r[3]<<12]
    V,SU,D=0x6e,0x6f,0x70
    c4=lambda r,v:[0x12|r<<8|v<<12]; c16=lambda r,v:[0x13|r<<8,v]
    code={'init':(1,1,1,inv(D,'ainit',0)+[0x0e]),
     'create':(5,2,2,inv(SU,'acreate',3,4)+[0x22,ti[WV]]+inv(D,'winit',0,3)+[0x14|1<<8,0x1016,0xff0a]+inv(V,'bg',0,1)+c4(1,1)+inv(V,'keep',0,1)
        +c16(1,0x1706)+inv(V,'sysui',0,1)+inv(V,'sett',0)+[0x0c|2<<8]+c4(1,1)+inv(V,'js',2,1)+inv(V,'dom',2,1)+c16(1,100)+inv(V,'zoom',2,1)
        +inv(V,'setcv',3,0)+[0x1a|1<<8,si[URL]]+inv(V,'load',0,1)+[0x0e]),
     'bk':(2,1,2,c4(0,1)+inv(V,'back',1,0)+[0x0e])}
    def ul(v):
        o=b''
        while 1:
            b=v&127;v>>=7
            if v:o+=bytes([b|128])
            else:return o+bytes([b])
    hs=0x70;o_s=hs;o_t=o_s+4*len(strs);o_p=o_t+4*len(types);o_m=o_p+12*len(protos);o_c=o_m+8*len(ms);o_d=o_c+32
    data=b'';mp=[(0,1,0),(1,len(strs),o_s),(2,len(types),o_t),(3,len(protos),o_p),(5,len(ms),o_m),(6,1,o_c)]
    here=lambda:o_d+len(data)
    co={}
    mp.append((0x2001,3,here()))
    for k,(rg,i,ou,ins) in code.items(): data=pad(data);co[k]=here();data+=P('<HHHHII',rg,i,ou,0,0,len(ins))+b''.join(P('<H',w) for w in ins)
    data=pad(data);tl={};pl=sorted({p[1] for p in protos if p[1]});mp.append((0x1001,len(pl),here()))
    for a in pl: data=pad(data);tl[a]=here();data+=P('<I',len(a))+b''.join(P('<H',ti[t]) for t in a)
    mp.append((0x2002,len(strs),here()));so=[]
    for s in strs: so.append(here());data+=ul(len(s))+s.encode()+b'\0'
    cd=here();mp.append((0x2000,1,cd))
    vs=sorted(['create','bk'],key=lambda k:mi[M[k]]);acc={'create':4,'bk':1}
    data+=ul(0)+ul(0)+ul(1)+ul(2)+ul(mi[M['init']])+ul(0x10001)+ul(co['init']);pv=0
    for k in vs: data+=ul(mi[M[k]]-pv)+ul(acc[k])+ul(co[k]);pv=mi[M[k]]
    data=pad(data);mo=here();mp.append((0x1000,1,mo));data+=P('<I',len(mp))+b''.join(P('<HHII',t,0,n,o) for t,n,o in mp)
    ids=b''.join(P('<I',o) for o in so)+b''.join(P('<I',si[t]) for t in types)+b''.join(P('<III',si[sh((0,0)+p)],ti[p[0]],tl.get(p[1],0)) for p in protos)\
       +b''.join(P('<HHI',ti[q[0]],pi[(q[2],q[3])],si[q[1]]) for q in ms)+P('<IIIIIIII',ti[CLS],1,ti[ACT],0,0xffffffff,0,cd,0)
    tot=o_d+len(data)
    rest=P('<IIIIII',tot,0x70,0x12345678,0,0,mo)+P('<IIIIIIIIIIII',len(strs),o_s,len(types),o_t,len(protos),o_p,0,0,len(ms),o_m,1,o_c)+P('<II',len(data),o_d)+ids+data
    sg=hashlib.sha1(rest).digest();return b'dex\n035\0'+P('<I',zlib.adler32(sg+rest))+sg+rest
# ---- zip
rd=lambda f:open(f,'rb').read()
ent=[('AndroidManifest.xml',axml(man),1),('classes.dex',dex(),0),('resources.arsc',arsc(),0),('res/ic_full.png',rd('ic_full.png'),0),('res/ic_bg.png',rd('ic_bg.png'),0),('res/ic_fg.png',rd('ic_fg.png'),0),('res/ic.xml',axml(adaptive),1),('assets/index.html',rd('app.html'),1)]
bio=io.BytesIO()
with zipfile.ZipFile(bio,'w') as z:
    for n,d,c in ent:
        i=zipfile.ZipInfo(n,(2026,12,28,12,0,0));i.compress_type=8 if c else 0
        if not c:
            st=bio.tell()+30+len(n)+6;p=-st%4;i.extra=P('<HHH',0xd935,2+p,4)+b'\0'*p
        z.writestr(i,d)
raw=bio.getvalue();eo=raw.rfind(b'PK\5\6');co=struct.unpack('<I',raw[eo+16:eo+20])[0]
# ---- v2 signature
def chunks(sec):
    r=[]
    for s in sec:
        for i in range(0,len(s),1<<20): c=s[i:i+(1<<20)];r.append(hashlib.sha256(b'\xa5'+P('<I',len(c))+c).digest())
    return hashlib.sha256(b'\x5a'+P('<I',len(r))+b''.join(r)).digest()
lp=lambda b:P('<I',len(b))+b
key=ser.load_pem_private_key(rd('key.pem'),None);cert=x509.load_pem_x509_certificate(rd('cert.pem'))
ALG=0x0103;dg=chunks([raw[:co],raw[co:eo],raw[eo:]])
sd=lp(lp(P('<I',ALG)+lp(dg)))+lp(lp(cert.public_bytes(ser.Encoding.DER)))+lp(b'')
sig=key.sign(sd,padding.PKCS1v15(),hashes.SHA256())
pub=key.public_key().public_bytes(ser.Encoding.DER,ser.PublicFormat.SubjectPublicKeyInfo)
v2=lp(lp(lp(sd)+lp(lp(P('<I',ALG)+lp(sig)))+lp(pub)))
pair=P('<QI',len(v2)+4,0x7109871a)+v2;sz=len(pair)+24
blk=P('<Q',sz)+pair+P('<Q',sz)+b'APK Sig Block 42'
eocd=bytearray(raw[eo:]);eocd[16:20]=P('<I',co+len(blk))
open('Emberpack.apk','wb').write(raw[:co]+blk+raw[co:eo]+bytes(eocd));print('ok',co+len(blk)+eo-co+len(eocd))
