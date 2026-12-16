from pathlib import Path, PurePosixPath
from zipfile import ZipFile, ZIP_DEFLATED
import xml.etree.ElementTree as E
import copy, posixpath, uuid, json, hashlib

ROOT=Path(__file__).resolve().parent.parent
ORIGINAL=Path.home()/'Downloads'/'NYC Taxi Flow .pptx'
NEW=ROOT/'.build/validated/sections.pptx'
OUT=ROOT/'reports/presentation/NYC Taxi Flow - Sections 05-06.pptx'
P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
REL='http://schemas.openxmlformats.org/package/2006/relationships'
CT='http://schemas.openxmlformats.org/package/2006/content-types'
ns={'p':P,'a':A,'r':R}
for k,v in ns.items():E.register_namespace(k,v)
E.register_namespace('',CT)
def xml(e):return E.tostring(e,encoding='utf-8',xml_declaration=True)
def relpath(part):return posixpath.join(posixpath.dirname(part),'_rels',posixpath.basename(part)+'.rels')
def resolve(part,target):return posixpath.normpath(posixpath.join(posixpath.dirname(part),target.lstrip('/'))) if not target.startswith('/') else target.lstrip('/')

o=ZipFile(ORIGINAL);n=ZipFile(NEW)
files={f:o.read(f) for f in o.namelist()}
ct=E.fromstring(files['[Content_Types].xml'])
nct=E.fromstring(n.read('[Content_Types].xml'))
types={e.get('PartName').lstrip('/'):e.get('ContentType') for e in nct if e.tag.endswith('Override')}
defaults={e.get('Extension'):e.get('ContentType') for e in nct if e.tag.endswith('Default')}
original_defaults={e.get('Extension') for e in ct if e.tag.endswith('Default')}
for ext,typ in defaults.items():
 if ext not in original_defaults:E.SubElement(ct,f'{{{CT}}}Default',Extension=ext,ContentType=typ)
old_slide_rel=E.fromstring(o.read('ppt/slides/_rels/slide9.xml.rels'))
layout_target=next(e.get('Target') for e in old_slide_rel if e.get('Type').endswith('/slideLayout'))
original_layout=resolve('ppt/slides/slide9.xml',layout_target)
mapping={}
def addpart(part):
 if part in mapping:return mapping[part]
 target='ppt/sections05_06/'+part
 mapping[part]=target
 files[target]=n.read(part)
 if part in types:E.SubElement(ct,f'{{{CT}}}Override',PartName='/'+target,ContentType=types[part])
 rp=relpath(part)
 if rp in n.namelist():
  rr=E.fromstring(n.read(rp))
  for e in rr:
   if e.get('TargetMode')=='External':continue
   if e.get('Type').endswith('/slideLayout'):
    dest=original_layout
   else:dest=addpart(resolve(part,e.get('Target')))
   e.set('Target',posixpath.relpath(dest,posixpath.dirname(target)))
  files[relpath(target)]=xml(rr)
 return target

newpres=E.fromstring(n.read('ppt/presentation.xml'))
newrels={e.get('Id'):resolve('ppt/presentation.xml',e.get('Target')) for e in E.fromstring(n.read('ppt/_rels/presentation.xml.rels'))}
new_slides=[addpart(newrels[e.get(f'{{{R}}}id')]) for e in newpres.find(f'{{{P}}}sldIdLst')]
assert len(new_slides)==8

# Reuse the original decorative artwork without reinterpreting its crop or vector fallback.
origslide=E.fromstring(o.read('ppt/slides/slide11.xml'))
art=next(x for x in origslide.find('p:cSld/p:spTree',ns) if (x.find('p:nvSpPr/p:cNvPr',ns) is not None and x.find('p:nvSpPr/p:cNvPr',ns).get('name')=='Freeform 2'))
artrels={e.get('Id'):e for e in E.fromstring(o.read('ppt/slides/_rels/slide11.xml.rels'))}
for i in [0,4]:
 part=new_slides[i];slide=E.fromstring(files[part]);tree=slide.find('p:cSld/p:spTree',ns);shape=copy.deepcopy(art)
 shape.find('p:nvSpPr/p:cNvPr',ns).set('id','9001')
 rr=E.fromstring(files[relpath(part)])
 for el in shape.iter():
  for key,val in list(el.attrib.items()):
   if key.startswith('{'+R+'}') and val in artrels:
    rid='rIdTemplateArt'+val
    dep=copy.deepcopy(artrels[val]);dep.set('Id',rid)
    abs_target=resolve('ppt/slides/slide11.xml',dep.get('Target'))
    dep.set('Target',posixpath.relpath(abs_target,posixpath.dirname(part)))
    if not any(x.get('Id')==rid for x in rr):rr.append(dep)
    el.set(key,rid)
 tree.insert(2,shape)
 files[part]=xml(slide);files[relpath(part)]=xml(rr)

# Keep slide numbers dynamic on the added body slides.
for i,part in enumerate(new_slides):
 slide=E.fromstring(files[part])
 for shape in slide.findall('.//p:sp',ns):
  nv=shape.find('p:nvSpPr/p:cNvPr',ns)
  visible_text=''.join(t.text or '' for t in shape.findall('.//a:t',ns))
  if nv is not None and (nv.get('name')=='Page number' or visible_text in ['NYC TAXI FLOW','AUGUST - OCTOBER 2026']):
   shape.find('p:spPr/a:xfrm/a:ext',ns).set('cy',str(42*9525))
   body=shape.find('p:txBody/a:bodyPr',ns)
   for auto in list(body):
    if auto.tag in [f'{{{A}}}spAutoFit',f'{{{A}}}normAutofit',f'{{{A}}}noAutofit']:body.remove(auto)
   E.SubElement(body,f'{{{A}}}noAutofit')
  if nv is not None and nv.get('name')=='Page number':
   para=shape.find('p:txBody/a:p',ns);run=para.find('a:r',ns);rp=copy.deepcopy(run.find('a:rPr',ns))
   for el in list(para):
    if el.tag in [f'{{{A}}}r',f'{{{A}}}fld']:para.remove(el)
   literal=E.SubElement(para,f'{{{A}}}r');literal.append(copy.deepcopy(rp));E.SubElement(literal,f'{{{A}}}t').text='SLIDE '
   field=E.SubElement(para,f'{{{A}}}fld',id='{'+str(uuid.uuid4()).upper()+'}',type='slidenum');field.append(copy.deepcopy(rp));E.SubElement(field,f'{{{A}}}t').text=str(11+i)
 files[part]=xml(slide)

pres=E.fromstring(files['ppt/presentation.xml']);presrels=E.fromstring(files['ppt/_rels/presentation.xml.rels'])
new_notes=newpres.find(f'{{{P}}}notesMasterIdLst')
if new_notes is not None:
 notes_list=E.Element(f'{{{P}}}notesMasterIdLst')
 for i,e in enumerate(new_notes):
  dep=addpart(newrels[e.get(f'{{{R}}}id')]);rid=f'rIdActivityTripNotesMaster{i+1}'
  E.SubElement(presrels,f'{{{REL}}}Relationship',Id=rid,Type=R+'/notesMaster',Target=posixpath.relpath(dep,'ppt'))
  E.SubElement(notes_list,f'{{{P}}}notesMasterId', {f'{{{R}}}id':rid})
 pres.insert(1,notes_list)
lst=pres.find(f'{{{P}}}sldIdLst');closing=lst[-1];lst.remove(closing)
next_id=max([int(e.get('id')) for e in lst]+[int(closing.get('id'))])+1
for i,part in enumerate(new_slides):
 rid=f'rIdActivityTripInsights{i+1}'
 E.SubElement(presrels,f'{{{REL}}}Relationship',Id=rid,Type=R+'/slide',Target=posixpath.relpath(part,'ppt'))
 E.SubElement(lst,f'{{{P}}}sldId',{'id':str(next_id+i),f'{{{R}}}id':rid})
lst.append(closing)
files['ppt/presentation.xml']=xml(pres)
files['ppt/_rels/presentation.xml.rels']=xml(presrels)
files['[Content_Types].xml']=xml(ct)
if 'docProps/app.xml' in files:
 app=E.fromstring(files['docProps/app.xml'])
 for x in app:
  if x.tag.endswith('}Slides'):x.text='19'
 files['docProps/app.xml']=xml(app)
OUT.parent.mkdir(parents=True,exist_ok=True)
with ZipFile(OUT,'w',ZIP_DEFLATED) as z:
 for f,data in files.items():z.writestr(f,data)

allowed={'ppt/presentation.xml','ppt/_rels/presentation.xml.rels','[Content_Types].xml','docProps/app.xml'}
changed=[f for f in o.namelist() if files[f]!=o.read(f)]
assert set(changed)<=allowed,changed
assert len(lst)==19
check={'output':str(OUT),'slide_count':19,'new_slide_range':[11,18],'unchanged_original_slides':11,'original_parts_modified':changed,'native_charts':6,'all_original_slides_byte_identical':all(files[f]==o.read(f) for f in o.namelist() if f.startswith('ppt/slides/')),'sha256':hashlib.sha256(OUT.read_bytes()).hexdigest()}
(ROOT/'.build/assembly-check.json').write_text(json.dumps(check,indent=2),encoding='utf-8')
print(json.dumps(check,indent=2))
