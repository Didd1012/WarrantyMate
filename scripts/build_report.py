"""Build the editable DOCX and typeset PDF from docs/report/design-report.md.

Usage:
  python scripts/build_report.py
  python scripts/build_report.py --academic --out-dir /path/to/submission

Python dependencies: python-docx, reportlab, Pillow.
Academic mode adds the supplied course cover; public mode omits student number.
"""
from pathlib import Path
import argparse, re, html, json
from PIL import Image as PILImage
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, PageBreak, Image, Table, TableStyle, KeepTogether)
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus.tableofcontents import TableOfContents

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'docs/report/design-report.md'
NAVY='#19353E'; TEAL='#176A59'; GRAY='#53615E'; LIGHT='#EAF2EE'

def blocks(text):
 lines=text.splitlines(); i=0; out=[]
 while i<len(lines):
  line=lines[i].strip()
  if not line:i+=1;continue
  m=re.match(r'^(#{1,3})\s+(.+)$',line)
  if m:out.append(('heading',len(m[1]),m[2]));i+=1;continue
  m=re.match(r'^!\[(.*?)\]\((.*?)\)$',line)
  if m:out.append(('image',m[1],m[2]));i+=1;continue
  if line.startswith('|'):
   rows=[]
   while i<len(lines) and lines[i].strip().startswith('|'):
    row=[x.strip() for x in lines[i].strip().strip('|').split('|')]
    if not all(re.fullmatch(r':?-+:?',x.replace(' ','')) for x in row):rows.append(row)
    i+=1
   out.append(('table',rows));continue
  if line.startswith('<!--'):
   if 'PAGEBREAK' in line:out.append(('pagebreak',))
   i+=1;continue
  if re.match(r'^[-*] ',line):out.append(('bullet',line[2:]));i+=1;continue
  para=[line];i+=1
  while i<len(lines) and lines[i].strip() and not re.match(r'^(#{1,3})\s|^!\[|^\||^<!--|^[-*] ',lines[i].strip()):
   para.append(lines[i].strip());i+=1
  out.append(('paragraph',' '.join(para)))
 return out

def inline(text, pdf=False):
 t=html.escape(text)
 t=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',lambda m:f'<a href="{m[2]}" color="{TEAL}">{m[1]}</a>' if pdf else m[1]+' ('+m[2]+')',t)
 t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t)
 t=re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)',r'<i>\1</i>',t)
 t=re.sub(r'`([^`]+)`',r'<font face="Courier">\1</font>' if pdf else r'\1',t)
 return t

def plain(text):
 return re.sub(r'\*\*|\*|`','',re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'\1',text))

def imagepath(rel):
 p=(SOURCE.parent/rel).resolve()
 if not p.exists() and 'assets/' in rel:p=ROOT/rel[rel.index('assets/'):]
 if not p.exists():raise FileNotFoundError(p)
 return p

def dims(path):
 w,h=PILImage.open(path).size
 maxw=451.3;maxh=303
 if '06-mobile' in path.name:maxw=155;maxh=360
 if 'diagrams' in str(path):maxh=315
 if '01-structure' in path.name:maxh=345
 scale=min(maxw/w,maxh/h)
 return w*scale,h*scale

def wants_page(level,title):
 if level==1:return True
 return bool(re.match(r'^(2\.[2345]|3\.[2-9]|4\.[23])\b',title))

# Locate common TrueType fonts; default PDF core fonts are an acceptable fallback.
def fonts():
 root=Path('/usr/share/fonts/truetype/liberation')
 registered=False
 if root.exists():
  for name,file in [('Body','LiberationSerif-Regular.ttf'),('Body-Bold','LiberationSerif-Bold.ttf'),('Body-Italic','LiberationSerif-Italic.ttf'),('Body-BoldItalic','LiberationSerif-BoldItalic.ttf'),('UI','LiberationSans-Regular.ttf'),('UI-Bold','LiberationSans-Bold.ttf')]:
   pdfmetrics.registerFont(TTFont(name,str(root/file)))
  pdfmetrics.registerFontFamily('Body',normal='Body',bold='Body-Bold',italic='Body-Italic',boldItalic='Body-BoldItalic')
  registered=True
 pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
 return ('Body','Body-Bold','UI','UI-Bold') if registered else ('Times-Roman','Times-Bold','Helvetica','Helvetica-Bold')
BODY,BOLD,UI,UIB=fonts()
styles={
 'body':ParagraphStyle('body',fontName=BODY,fontSize=11,leading=16.5,textColor=colors.HexColor('#182E35'),alignment=TA_JUSTIFY,spaceAfter=8,allowWidows=0,allowOrphans=0),
 'h1':ParagraphStyle('h1',fontName=BOLD,fontSize=18,leading=23,spaceAfter=15,textColor=colors.HexColor(NAVY),keepWithNext=True),
 'h2':ParagraphStyle('h2',fontName=BOLD,fontSize=13,leading=18,spaceBefore=11,spaceAfter=9,textColor=colors.HexColor(TEAL),keepWithNext=True),
 'h3':ParagraphStyle('h3',fontName=BOLD,fontSize=11,leading=16,spaceBefore=8,spaceAfter=6,textColor=colors.HexColor(NAVY),keepWithNext=True),
 'caption':ParagraphStyle('caption',fontName=BODY,fontSize=9,leading=12.5,spaceBefore=7,spaceAfter=11,textColor=colors.HexColor(GRAY)),
 'cell':ParagraphStyle('cell',fontName=BODY,fontSize=9,leading=12,textColor=colors.HexColor(NAVY)),
 'headcell':ParagraphStyle('headcell',fontName=BOLD,fontSize=9,leading=12,textColor=colors.white),
 'cover':ParagraphStyle('cover',fontName=BOLD,fontSize=25,leading=33,alignment=TA_CENTER,textColor=colors.HexColor(NAVY),spaceAfter=18),
 'subtitle':ParagraphStyle('subtitle',fontName=UI,fontSize=13,leading=20,alignment=TA_CENTER,textColor=colors.HexColor(TEAL),spaceAfter=14),
 'chinese':ParagraphStyle('chinese',fontName='STSong-Light',fontSize=27,leading=36,alignment=TA_CENTER,textColor=colors.HexColor(NAVY),spaceAfter=10),
}
class ReportDoc(BaseDocTemplate):
 def afterFlowable(self,f):
  if isinstance(f,Paragraph) and f.style.name=='h1':
   t=f.getPlainText()
   if t!='Contents':
    key='h'+str(self.page)
    self.canv.bookmarkPage(key);self.canv.addOutlineEntry(t,key,0,False)
    self.notify('TOCEntry',(0,t,self.page,key))

def footer(canvas,doc):
 if doc.page==1:return
 canvas.saveState();canvas.setStrokeColor(colors.HexColor('#D6E0DA'));canvas.line(72,51,A4[0]-72,51)
 canvas.setFont(UI,8);canvas.setFillColor(colors.HexColor(GRAY))
 canvas.drawString(72,37,'JINAN UNIVERSITY  |  HCI · PROJECT PART 3')
 canvas.drawRightString(A4[0]-72,37,str(doc.page));canvas.restoreState()

def pdf_cover(story,academic):
 story.extend([Spacer(1,45),Paragraph('暨 南 大 学',styles['chinese']),Paragraph('J I N A N   U N I V E R S I T Y',styles['subtitle']),Spacer(1,31),Paragraph('WarrantyMate',styles['cover']),Paragraph('A User-Centered Web Application<br/>for Personal Warranty Management',styles['subtitle']),Spacer(1,13),Paragraph('Project Part 3<br/><b>Interaction and Interface Design</b>',styles['subtitle']),Spacer(1,27)])
 rows=[('Academic unit','International School'),('Department / programme','Computer Science and Technology'),('Author','Zhao Wendi'),('Project type','Individual project'),('Instructor','Long Jinyi'),('Date','December 14, 2026')]
 if academic:
  rows.insert(3,('Student number',args.student_number))
  rows=[(a,b+' <font name="STSong-Light">(赵文帝)</font>' if a=='Author' else b+' <font name="STSong-Light">(龙锦益)</font>' if a=='Instructor' else b) for a,b in rows]
 table=Table([[Paragraph(a,styles['cell']),Paragraph(b,styles['cell'])] for a,b in rows],colWidths=[158,263],hAlign='CENTER')
 table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),10),('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#D9E2DC'))]))
 story.extend([table,Spacer(1,30),Paragraph('Human-Computer Interaction · Design report and accompanying prototype',styles['caption']),PageBreak()])

def build_pdf(parsed,path,academic):
 doc=ReportDoc(str(path),pagesize=A4,leftMargin=72,rightMargin=72,topMargin=66,bottomMargin=66,title='WarrantyMate — Project Part 3: Interaction and Interface Design',author='Zhao Wendi',subject='Human-Computer Interaction design report')
 frame=Frame(doc.leftMargin,doc.bottomMargin,doc.width,doc.height,id='normal',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)
 doc.addPageTemplates([PageTemplate(id='normal',frames=frame,onPage=footer)])
 story=[];pdf_cover(story,academic)
 story.append(Paragraph('Contents',styles['h1']))
 toc=TableOfContents();toc.levelStyles=[ParagraphStyle('TOC',fontName=BODY,fontSize=11,leading=19,spaceBefore=10,leftIndent=0,firstLineIndent=0)]
 story.extend([toc,Spacer(1,22),Paragraph('The main report follows the assignment structure (Sections 1–5). Appendices provide the planned evaluation, verification scope, and authorship statement.',styles['body'])])
 i=0
 while i<len(parsed):
  b=parsed[i]
  if b[0]=='heading':
   level,title=b[1:]
   if wants_page(level,title):story.append(PageBreak())
   if level==2 and re.match(r'^\[\d+\]',title):
    group=[Paragraph(inline(title,True),styles['h2'])]
    j=i+1
    while j<len(parsed) and parsed[j][0]=='paragraph':
     group.append(Paragraph(inline(parsed[j][1],True),styles['body']));j+=1
    story.append(KeepTogether(group));i=j-1
   else:story.append(Paragraph(inline(title,True),styles['h'+str(level)]))
  elif b[0]=='paragraph':
   style='caption' if re.match(r'^\*\*(Figure|Table) ',b[1]) else 'body'
   para=Paragraph(inline(b[1],True),styles[style])
   if b[1].startswith('**Table'):para.keepWithNext=True
   story.append(para)
  elif b[0]=='bullet':story.append(Paragraph('• '+inline(b[1],True),styles['body']))
  elif b[0]=='image':
   p=imagepath(b[2]);w,h=dims(p);im=Image(str(p),width=w,height=h,hAlign='CENTER');pair=[Spacer(1,4),im]
   if i+1<len(parsed) and parsed[i+1][0]=='paragraph' and parsed[i+1][1].startswith('**Figure'):
    pair.append(Paragraph(inline(parsed[i+1][1],True),styles['caption']));i+=1
   story.append(KeepTogether(pair))
  elif b[0]=='table':
   rows=b[1];n=len(rows[0]);widths=[doc.width/n]*n
   if n==3:widths=[doc.width*.25,doc.width*.56,doc.width*.19]
   if n==3 and rows[0][0]=='Task':widths=[doc.width*.35,doc.width*.36,doc.width*.29]
   if n==4:widths=[doc.width*.20,doc.width*.24,doc.width*.25,doc.width*.31]
   cells=[[Paragraph(inline(v,True),styles['headcell' if ri==0 else 'cell']) for v in row] for ri,row in enumerate(rows)]
   t=Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT')
   t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor(TEAL)),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F3F6F3')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,-1),(-1,-1),.5,colors.HexColor('#CBD8D0'))]))
   story.extend([t,Spacer(1,12)])
  elif b[0]=='pagebreak':story.append(PageBreak())
  i+=1
 doc.multiBuild(story)

def add_rich(paragraph,text):
 # Only the inline styles used in this report are supported; links retain URLs.
 tokens=re.split(r'(\*\*.+?\*\*|(?<!\*)\*[^*]+\*(?!\*)|\[[^\]]+\]\(https?://[^)]+\)|`[^`]+`)',text)
 for token in tokens:
  if not token:continue
  if token.startswith('**'):
   r=paragraph.add_run(token[2:-2]);r.bold=True
  elif token.startswith('*'):
   r=paragraph.add_run(token[1:-1]);r.italic=True
  elif token.startswith('[') and '](' in token:
   m=re.match(r'\[([^\]]+)\]\(([^)]+)\)',token)
   rel=paragraph.part.relate_to(m[2],'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True)
   hyper=OxmlElement('w:hyperlink');hyper.set(qn('r:id'),rel)
   r=OxmlElement('w:r');pr=OxmlElement('w:rPr');col=OxmlElement('w:color');col.set(qn('w:val'),'176A59');pr.append(col);r.append(pr);t=OxmlElement('w:t');t.text=m[1];r.append(t);hyper.append(r);paragraph._p.append(hyper)
  else:paragraph.add_run(token.strip('`'))

def style_doc(d):
 sec=d.sections[0];sec.page_width=Inches(8.2677);sec.page_height=Inches(11.6929)
 sec.top_margin=Inches(.9167);sec.bottom_margin=Inches(.9167);sec.left_margin=sec.right_margin=Inches(1)
 sec.different_first_page_header_footer=True
 for name in ['Normal','Body Text']:
  st=d.styles[name];st.font.name='Times New Roman';st.font.size=Pt(11)
  st.paragraph_format.line_spacing=1.5;st.paragraph_format.space_after=Pt(8)
  st._element.rPr.rFonts.set(qn('w:eastAsia'),'SimSun')
 for name,size,color in [('Heading 1',18,'19353E'),('Heading 2',13,'176A59'),('Heading 3',11,'19353E')]:
  st=d.styles[name];st.font.name='Times New Roman';st.font.size=Pt(size);st.font.bold=True;st.font.color.rgb=RGBColor.from_string(color);st.paragraph_format.keep_with_next=True;st.paragraph_format.space_before=Pt(11);st.paragraph_format.space_after=Pt(9)
 cap=d.styles['Caption'];cap.font.name='Times New Roman';cap.font.size=Pt(9);cap.font.color.rgb=RGBColor.from_string('53615E');cap.paragraph_format.line_spacing=1.15
 footer_p=sec.footer.paragraphs[0];footer_p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
 run=footer_p.add_run('JINAN UNIVERSITY  |  HCI · PART 3   •   ');run.font.name='Arial';run.font.size=Pt(8)
 field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer_p._p.append(field)
 d.core_properties.title='WarrantyMate — Project Part 3: Interaction and Interface Design';d.core_properties.author='Zhao Wendi';d.core_properties.subject='Human-Computer Interaction design report'

def build_docx(parsed,path,academic):
 d=Document();style_doc(d)
 for text,size in [('暨 南 大 学',27),('JINAN UNIVERSITY',15),('',8),('WarrantyMate',29),('A User-Centered Web Application for\nPersonal Warranty Management',16),('',8),('Human-Computer Interaction',13),('Project Part 3: Interaction and Interface Design',15)]:
  p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=p.add_run(text);r.bold=size>=15;r.font.size=Pt(size);r.font.color.rgb=RGBColor.from_string('19353E')
 rows=[('Academic unit','International School (国际学院)'),('Department / programme','Computer Science and Technology'),('Author','Zhao Wendi (赵文帝)'),('Project type','Individual project'),('Instructor','Long Jinyi (龙锦益)'),('Date','December 14, 2026')]
 if academic:rows.insert(3,('Student number',args.student_number))
 t=d.add_table(rows=0,cols=2);t.style='Light Shading Accent 1'
 for a,b in rows:
  cells=t.add_row().cells;cells[0].text=a;cells[1].text=b
 d.add_page_break();d.add_heading('Contents',level=1)
 for b in parsed:
  if b[0]=='heading' and b[1]==1:d.add_paragraph(b[2])
 d.add_paragraph('The main report follows the assignment structure. Appendices provide the planned evaluation, verification scope, and authorship statement.')
 for b in parsed:
  if b[0]=='heading':
   level,title=b[1:]
   if wants_page(level,title):d.add_page_break()
   d.add_heading(plain(title),level=level)
  elif b[0] in ['paragraph','bullet']:
   style='Caption' if re.match(r'^\*\*(Figure|Table) ',b[1]) else ('List Bullet' if b[0]=='bullet' else 'Normal')
   p=d.add_paragraph(style=style);add_rich(p,b[1])
  elif b[0]=='image':
   path_=imagepath(b[2]);w,h=dims(path_);p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True
   pic=p.add_run().add_picture(str(path_),width=Pt(w),height=Pt(h));pic._inline.docPr.set('descr',b[1])
  elif b[0]=='table':
   rows=b[1];t=d.add_table(rows=0,cols=len(rows[0]));t.style='Light Shading Accent 1'
   for ri,row in enumerate(rows):
    cells=t.add_row().cells
    for c,txt in zip(cells,row):
     p=c.paragraphs[0];p.paragraph_format.line_spacing=1.1;p.paragraph_format.space_after=Pt(4);p.paragraph_format.space_before=Pt(3);add_rich(p,txt)
     for r in p.runs:r.font.size=Pt(9);r.bold=(ri==0)
    if ri==0:
     el=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(el)
   d.add_paragraph()
  elif b[0]=='pagebreak':d.add_page_break()
 d.save(path)

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--academic',action='store_true');parser.add_argument('--student-number',default='',help='Academic cover only; never stored in public source.');parser.add_argument('--out-dir',type=Path);args=parser.parse_args()
 if args.academic and not args.student_number:parser.error('--academic requires --student-number')
 out=args.out_dir or ROOT/'docs/report';out.mkdir(parents=True,exist_ok=True)
 raw=SOURCE.read_text(encoding='utf-8');raw=raw[raw.index('# 1. Abstract'):]
 parsed=blocks(raw)
 stem='CST_P3_赵文帝' if args.academic else 'design-report'
 build_pdf(parsed,out/(stem+'.pdf'),args.academic);build_docx(parsed,out/(stem+'.docx'),args.academic)
 abstract=re.search(r'# 1\. Abstract\s+(.+?)\n\n',raw,re.S)[1]
 print(json.dumps({'pdf':str(out/(stem+'.pdf')),'docx':str(out/(stem+'.docx')),'abstract_words':len(abstract.split())},ensure_ascii=False,indent=2))
