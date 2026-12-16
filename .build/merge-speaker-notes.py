from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import xml.etree.ElementTree as E
import posixpath,json,copy,hashlib
root=Path(__file__).resolve().parent.parent
source=root/'.build/source-for-notes.pptx'
authored=root/'.build/authored-speaker-notes.pptx'
out=root/'reports/presentation/NYC Taxi Flow - Sections 05-06 - Speaker Notes.pptx'
P='http://schemas.openxmlformats.org/presentationml/2006/main';A='http://schemas.openxmlformats.org/drawingml/2006/main';R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
ns={'p':P,'a':A}
E.register_namespace('p',P);E.register_namespace('a',A);E.register_namespace('r',R)
def resolve(part,target):return target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join(posixpath.dirname(part),target))
def slides(z):
 e=E.fromstring(z.read('ppt/presentation.xml'));r={x.get('Id'):resolve('ppt/presentation.xml',x.get('Target')) for x in E.fromstring(z.read('ppt/_rels/presentation.xml.rels'))}
 return [r[x.get('{'+R+'}id')] for x in e.find('p:sldIdLst',ns)]
def notespart(z,slide):
 rp=posixpath.join(posixpath.dirname(slide),'_rels',posixpath.basename(slide)+'.rels')
 return next(resolve(slide,r.get('Target')) for r in E.fromstring(z.read(rp)) if r.get('Type').endswith('/notesSlide'))
def body(e):
 return next(s for s in e.findall('.//p:sp',ns) if (s.find('p:nvSpPr/p:nvPr/p:ph',ns) is not None and s.find('p:nvSpPr/p:nvPr/p:ph',ns).get('type')=='body'))
s=ZipFile(source);a=ZipFile(authored);files={p:s.read(p) for p in s.namelist()};ss=slides(s);aa=slides(a);changed=[]
content=json.loads((root/'.build/prep-speaker-content.json').read_text(encoding='utf-8'))
for v in content:
 i=v['slide']-1;part=notespart(s,ss[i]);e=E.fromstring(files[part]);b=body(e)
 newbody=body(E.fromstring(a.read(notespart(a,aa[i]))))
 b.remove(b.find('p:txBody',ns));b.append(copy.deepcopy(newbody.find('p:txBody',ns)))
 files[part]=E.tostring(e,encoding='utf-8',xml_declaration=True);changed.append(part)
 actual=' '.join(t.text or '' for t in e.findall('.//a:t',ns))
 assert all(x in actual for x in v['script']),v['slide']
 assert v['transition'] in actual
with ZipFile(out,'w',ZIP_DEFLATED) as z:
 for p,data in files.items():z.writestr(p,data)
diff=[p for p in s.namelist() if files[p]!=s.read(p)]
assert set(diff)==set(changed)
assert len(changed)==8
check={'output':str(out),'slide_count':len(ss),'changed_notes_slides':[x['slide'] for x in content],'changed_parts':diff,'all_slide_xml_and_charts_unchanged':all(files[p]==s.read(p) for p in s.namelist() if p not in changed),'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
(root/'.build/speaker-notes-check.json').write_text(json.dumps(check,indent=2),encoding='utf-8')
print(json.dumps(check,indent=2))
