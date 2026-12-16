from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import xml.etree.ElementTree as E
import posixpath,copy,uuid,json,hashlib
root=Path.cwd();src=root/'.build/complete56/validated/sections.pptx';o=ZipFile(Path.home()/'Downloads'/'NYC Taxi Flow .pptx');z=ZipFile(src)
P='http://schemas.openxmlformats.org/presentationml/2006/main';A='http://schemas.openxmlformats.org/drawingml/2006/main';R='http://schemas.openxmlformats.org/officeDocument/2006/relationships';REL='http://schemas.openxmlformats.org/package/2006/relationships';CT='http://schemas.openxmlformats.org/package/2006/content-types'
ns={'p':P,'a':A};E.register_namespace('p',P);E.register_namespace('a',A);E.register_namespace('r',R);E.register_namespace('',CT)
def xml(e):return E.tostring(e,encoding='utf-8',xml_declaration=True)
def resolve(p,t):return t.lstrip('/') if t.startswith('/') else posixpath.normpath(posixpath.join(posixpath.dirname(p),t))
def rp(p):return posixpath.join(posixpath.dirname(p),'_rels',posixpath.basename(p)+'.rels')
files={f:z.read(f) for f in z.namelist()};ct=E.fromstring(files['[Content_Types].xml']);oldct=E.fromstring(o.read('[Content_Types].xml'))
types={x.get('Extension'):x.get('ContentType') for x in oldct if x.tag.endswith('Default')}
pres=E.fromstring(files['ppt/presentation.xml']);rels={x.get('Id'):resolve('ppt/presentation.xml',x.get('Target')) for x in E.fromstring(files['ppt/_rels/presentation.xml.rels'])}
slides=[rels[x.get('{'+R+'}id')] for x in pres.find('p:sldIdLst',ns)];assert len(slides)==10
art=next(x for x in E.fromstring(o.read('ppt/slides/slide11.xml')).find('p:cSld/p:spTree',ns) if x.find('p:nvSpPr/p:cNvPr',ns) is not None and x.find('p:nvSpPr/p:cNvPr',ns).get('name')=='Freeform 2')
artrels={x.get('Id'):x for x in E.fromstring(o.read('ppt/slides/_rels/slide11.xml.rels'))}
for i in [0,6]:
 part=slides[i];e=E.fromstring(files[part]);tree=e.find('p:cSld/p:spTree',ns);shape=copy.deepcopy(art);shape.find('p:nvSpPr/p:cNvPr',ns).set('id','9001');rr=E.fromstring(files[rp(part)])
 for el in shape.iter():
  for k,v in list(el.attrib.items()):
   if k.startswith('{'+R+'}') and v in artrels:
    rel=copy.deepcopy(artrels[v]);source=resolve('ppt/slides/slide11.xml',rel.get('Target'));target='ppt/media/section56-'+posixpath.basename(source);files[target]=o.read(source)
    ext=target.rsplit('.',1)[-1]
    if not any(x.get('Extension')==ext for x in ct):E.SubElement(ct,'{'+CT+'}Default',Extension=ext,ContentType=types[ext])
    rid='rIdTemplateArt'+v;rel.set('Id',rid);rel.set('Target',posixpath.relpath(target,posixpath.dirname(part)))
    if not any(x.get('Id')==rid for x in rr):rr.append(rel)
    el.set(k,rid)
 tree.insert(2,shape);files[part]=xml(e);files[rp(part)]=xml(rr)
for i,part in enumerate(slides,1):
 e=E.fromstring(files[part])
 for sh in e.findall('.//p:sp',ns):
  nv=sh.find('p:nvSpPr/p:cNvPr',ns);txt=''.join(t.text or '' for t in sh.findall('.//a:t',ns))
  if nv is not None and (nv.get('name')=='Page number' or txt in ['NYC TAXI FLOW','AUGUST - OCTOBER 2026']):
   sh.find('p:spPr/a:xfrm/a:ext',ns).set('cy',str(42*9525));body=sh.find('p:txBody/a:bodyPr',ns)
   for item in list(body):
    if item.tag.rsplit('}',1)[-1] in ['spAutoFit','normAutofit','noAutofit']:body.remove(item)
   E.SubElement(body,'{'+A+'}noAutofit')
  if nv is not None and nv.get('name')=='Page number':
   para=sh.find('p:txBody/a:p',ns);run=para.find('a:r',ns);pr=copy.deepcopy(run.find('a:rPr',ns))
   for item in list(para):
    if item.tag in ['{'+A+'}r','{'+A+'}fld']:para.remove(item)
   new=E.SubElement(para,'{'+A+'}r');new.append(copy.deepcopy(pr));E.SubElement(new,'{'+A+'}t').text='SLIDE '
   new=E.SubElement(para,'{'+A+'}fld',id='{'+str(uuid.uuid4()).upper()+'}',type='slidenum');new.append(copy.deepcopy(pr));E.SubElement(new,'{'+A+'}t').text=str(i)
 files[part]=xml(e)
files['[Content_Types].xml']=xml(ct)
out=root/'reports/presentation/NYC Taxi Flow - Sections 05-06 Complete.pptx'
with ZipFile(out,'w',ZIP_DEFLATED) as w:
 for f,d in files.items():w.writestr(f,d)
print(out)
print('Slides',len(slides),'charts',sum(f.endswith('.xml') and '/charts/chart' in f for f in files),'workbooks',sum(f.endswith('.xlsx') for f in files))
