from loguru import logger;logger.remove()
from androguard.core.apk import APK
from androguard.core.dex import DEX
from androguard.misc import AnalyzeAPK
import zipfile,struct,hashlib,zlib
a,ds,dx=AnalyzeAPK('Emberpack.apk')
print(a.get_package(),a.get_app_name(),a.get_main_activity(),a.get_min_sdk_version(),a.get_target_sdk_version(),a.get_permissions(),a.get_app_icon(),'v2',a.is_signed_v2())
from lxml import etree
print(etree.tostring(a.get_android_manifest_xml(),pretty_print=True).decode())
r=a.get_android_resources();print({hex(i):[(c.get_density(),v) for c,v in r.get_resolved_res_configs(i)] for i in(0x7f010000,0x7f020000,0x7f020001)})
from androguard.core.axml import AXMLPrinter
print(AXMLPrinter(a.get_file('res/ic.xml')).get_xml().decode())
b=a.get_dex();print('dex sum',struct.unpack('<I',b[8:12])[0]==zlib.adler32(b[12:]),b[12:32]==hashlib.sha1(b[32:]).digest())
for m in ds[0].get_encoded_methods():
    print(m.get_name(),m.get_descriptor(),m.get_access_flags_string())
    for i in m.get_instructions(): print('   ',i.get_name(),i.get_output())
z=zipfile.ZipFile('Emberpack.apk');print('zip',z.testzip());f=open('Emberpack.apk','rb').read()
for i in z.infolist():
    n,e=struct.unpack('<HH',f[i.header_offset+26:i.header_offset+30]);print(i.filename,i.compress_type,'align',(i.header_offset+30+n+e)%4)
