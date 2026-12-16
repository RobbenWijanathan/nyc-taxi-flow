from pathlib import Path
import json, html
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader

root=Path.cwd(); data=json.loads((root/'.build/complete56/speakers-id.json').read_text(encoding='utf-8'))
out=root/'output/pdf/NYC Taxi Flow - Sections 05-06 Complete - Naskah Indonesia.pdf';out.parent.mkdir(parents=True,exist_ok=True)
for n,f in [('Body','times.ttf'),('Bold','timesbd.ttf'),('Sans','arial.ttf'),('SansBold','arialbd.ttf')]:pdfmetrics.registerFont(TTFont(n,str(Path('C:/Windows/Fonts')/f)))
styles={'title':ParagraphStyle('title',fontName='Bold',fontSize=24,leading=27,spaceAfter=12),'head':ParagraphStyle('head',fontName='SansBold',fontSize=10,leading=13,textColor=colors.HexColor('#CC4E00'),spaceBefore=9,spaceAfter=4),'body':ParagraphStyle('body',fontName='Body',fontSize=12,leading=16,spaceAfter=9),'cue':ParagraphStyle('cue',fontName='Sans',fontSize=9.5,leading=13,spaceAfter=7),'kicker':ParagraphStyle('kicker',fontName='SansBold',fontSize=9,leading=12,textColor=colors.HexColor('#CC4E00'),spaceAfter=8)}
story=[]
def p(t,s):story.append(Paragraph(html.escape(t),styles[s]))
for i,x in enumerate(data):
 if i:story.append(PageBreak())
 p(('BAGIAN 05' if x['slide']<7 else 'BAGIAN 06')+'  /  SLIDE '+str(x['slide']),'kicker')
 p(x['title'],'title')
 p(f"Pengingat: {x['memory']}  |  Sekitar {x['seconds']} detik",'cue')
 p('YANG DITUNJUKKAN','head');p(x['visual'],'cue')
 p('NASKAH','head')
 for line in x['script']:p(line,'body')
 p('TRANSISI','head');p(x['transition'],'body')
 p('CATATAN PENTING','head');p(x['boundary'],'cue')
def footer(c,d):
 c.saveState();c.setStrokeColor(colors.HexColor('#FFA51F'));c.setLineWidth(2);c.line(48,753,564,753);c.setFont('SansBold',8);c.drawString(48,764,'NYC TAXI FLOW');c.setFont('Sans',8);c.drawRightString(564,764,'NASKAH PRESENTASI  /  BAGIAN 05 DAN 06');c.setStrokeColor(colors.HexColor('#DAD6CE'));c.setLineWidth(.4);c.line(48,38,564,38);c.drawString(48,25,'Agustus-Oktober 2026');c.drawRightString(564,25,str(d.page));c.restoreState()
SimpleDocTemplate(str(out),pagesize=(612,792),rightMargin=48,leftMargin=48,topMargin=65,bottomMargin=50,title='NYC Taxi Flow - Naskah Bagian 05-06 Lengkap').build(story,onFirstPage=footer,onLaterPages=footer)
r=PdfReader(out);assert len(r.pages)==10
for i,(page,spec) in enumerate(zip(r.pages,data)):
 t=page.extract_text();assert spec['title'] in t and 'TRANSISI' in t,(i,t)
print(out,'pages',len(r.pages),'bytes',out.stat().st_size)
