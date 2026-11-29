import json,math,html
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
root=Path(__file__).resolve().parents[1]
S=json.loads((root/'source_build/slides.json').read_text())
from reportlab.pdfbase.pdfmetrics import Font
pdfmetrics.registerFont(Font('Arial','Helvetica','WinAnsiEncoding'))
pdfmetrics.registerFont(Font('ArialBold','Helvetica-Bold','WinAnsiEncoding'))
W,H=1600,900
out=root/'documents/THA_Internship_Scientific_Presentation.pdf';c=canvas.Canvas(str(out),pagesize=(W,H));c.setTitle('TH Augsburg Internship Research - Tasks, Methods and Evidence');c.setAuthor('Nayeem Faisal')
issues=[]
def text(v,x,y,w,h,z=40,bold=False,col='#111111'):
 font='ArialBold' if bold else 'Arial';lines=[]
 for para in str(v).split('\n'):
  line=''
  for word in para.split():
   trial=(line+' '+word).strip()
   if pdfmetrics.stringWidth(trial,font,z)>w and line:lines.append(line);line=word
   else:line=trial
  lines.append(line)
 lead=z*1.18
 if len(lines)*lead>h+5:issues.append((c.getPageNumber(),str(v)[:50],len(lines)*lead,h))
 c.setFillColor(colors.HexColor(col));c.setFont(font,z)
 for i,line in enumerate(lines):c.drawString(x,H-y-z*.86-i*lead,line)
def rule(y):
 c.setStrokeColor(colors.HexColor('#CCCCCC'));c.setLineWidth(1.5);c.line(90,H-y,1510,H-y)
def image(path,x,y,w,h):
 im=ImageReader(str(path));iw,ih=im.getSize();scale=min(w/iw,h/ih);a,b=iw*scale,ih*scale;c.drawImage(im,x+(w-a)/2,H-y-(h+b)/2,a,b,mask='auto')
def rect(x,y,w,h,col):c.setFillColor(colors.HexColor(col));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def bars(chart):
 vals=[1.139026953,1.120030914] if chart=='cambridge' else [.009208604,.007976748];mx=1.35 if chart=='cambridge' else .011;labels=['Baseline','Locked model' if chart=='cambridge' else 'Demo model']
 for k,(v,label) in enumerate(zip(vals,labels)):
  y=345+k*170;text(label,90,y,300,90,38,True);rect(405,y,530*v/mx,65,'#777777' if k==0 else '#111111');text(f'{v:.5f} ohm',405,y+82,530,60,36,True)
 text('Root mean squared error (lower is better)',90,680,900,70,30)
for d in S:
 n=d['number'];c.bookmarkPage(f'slide-{n}');c.addOutlineEntry(d['title'].replace('\n',' '),f'slide-{n}',0,False)
 rect(0,0,W,H,'#FFFFFF');text(f'{n:02}',1240,620,300,250,210,True,'#EAEAEA');image(root/'assets/tha-logo.png',1260,28,250,65)
 if n==1:
  text('TH AUGSBURG\nRESEARCH INTERNSHIP',90,65,980,115,34,True);text(d['title'],90,240,1420,235,78,True);text(d['sub'],90,520,1400,120,44);text('16 June - 30 November 2026',90,690,1400,60,34);text('Nayeem Faisal / International Information Systems\nExaminer: Prof. Dr. rer. nat. Jana Görmer-Redding',90,770,1400,90,30)
 else:
  text(d['title'],90,110,1410,125,58,True);rule(245)
  kind=d['kind']
  if kind=='science':
   for k,v in enumerate(d['equations']):text(v,90,285+k*65,1420,65,43,True)
   for k,a in enumerate(d['rows']):text(a[0],90,510+k*115,355,70,34,True);text(a[1],480,510+k*115,1020,110,35)
  elif kind=='grid':
   for k,a in enumerate(d['items']):
    x=90+(k%2)*750;y=280+(k//2)*220;text(a[0],x,y,665,65,40,True);text(a[1],x,y+70,665,145,38)
  elif kind=='flow':
   for k,a in enumerate(d['steps']):
    x=90+k*485;text(f'{k+1:02}',x,285,420,70,52,True);text(a[0],x,380,425,105,42,True);text(a[1],x,500,425,245,40)
  elif kind=='metrics':
   for k,a in enumerate(d['metrics']):
    x=90+(k%2)*750;y=300+(k//2)*210;text(a[0],x,y,680,100,62 if k==3 else 82,True);text(a[1],x,y+105,680,80,40)
  elif kind=='comparison':
   bars(d['chart'])
   for k,a in enumerate(d['rows']):text(a[0],1040,295+k*145,455,52,35,True);text(a[1],1040,350+k*145,455,105,34)
  elif kind=='quality':
   rr=[['Cambridge','20,581 / 20,594',99.94],['Panasonic','31 / 33',93.94],['RADAR4KIT','66 / 456',14.47],['Stanford','182 / 182',100],['Molicell','101 / 101',100]]
   for k,a in enumerate(rr):
    y=285+k*86;text(a[0],90,y,340,60,36,True);rect(450,y+8,600,36,'#EEEEEE');rect(450,y+8,600*a[2]/100,36,'#111111');text(a[1],1110,y,400,60,36)
  elif kind=='columns':
   for k,a in enumerate([d['left'],d['right']]):
    x=90+k*750;text(a[0],x,285,665,70,44,True)
    for j,v in enumerate(a[1:]):text(v,x,390+j*90,665,90,38)
  elif kind=='table':
   xs=[90,570,1070];ws=[450,470,440]
   for k,v in enumerate(d['headers']):text(v,xs[k],285,ws[k],85,34,True)
   for k,r in enumerate(d['rows']):
    y=385+k*86;rule(y-14)
    for j,v in enumerate(r):text(v,xs[j],y,ws[j],85,34)
  elif kind=='image':
   image(root/'research_source'/d['image'],90,270,1420,405);text(d['caption'],90,685,1400,65,33)
   c.linkURL('https://nayeemfaisal.github.io/LLM-Wiki-Site/'+d['image'],(90,H-675,1510,H-270),relative=0)
  elif kind=='weeks':
   for k,a in enumerate(d['items']):
    y=280+k*245;text(a['label'],90,y,335,105,34,True);text(a['title'],460,y,1050,95,40,True);text(a['deliverable'],460,y+105,1020,115,36);text(a['evidence'],90,y+125,335,90,29)
  elif kind=='timeline':
   for k,a in enumerate(d['rows']):y=280+k*73;text(a[0],90,y,330,60,34,True);text(a[1],450,y,1050,65,36)
  elif kind=='closing':
   for k,a in enumerate(d['rows']):y=285+k*140;text(a[0],90,y,375,100,38,True);text(a[1],495,y,740,120,38)
   image(root/'assets/website_qr.png',1265,300,245,245);text('WEBSITE',1265,565,250,60,28,True)
  else:
   for k,a in enumerate(d['rows']):y=285+k*150;text(a[0],90,y,385,95,36,True);text(a[1],500,y,990,130,40)
  if d.get('bottom'):
   text(d['bottom'],90,755,1400,90,32,True)
   if d['kind']=='closing':c.linkURL('https://nayeemfaisal.github.io/LLM-Wiki-Site/',(90,65,1510,145),relative=0)
 for j,(url,path) in enumerate(zip(d['sourceURLs'],d['sources'])):
  y=842+(j%3)*16;x=90+(j//3)*730;label=f'Evidence {n}.{j+1}: '+(path if len(path)<82 else path[:79]+'...')
  text(label,x,y,700,18,12);c.linkURL(url,(x,H-y-16,x+700,H-y),relative=0)
 c.showPage()
c.save()
(root/'source_build/pdf-layout-check.json').write_text(json.dumps(issues,indent=2));print('PDF created',len(S),'slides; fit warnings:',issues)
# Complete evidence catalog: every indexed record with website and GitHub links.
e=json.loads((root/'source_build/evidence.json').read_text())
styles=getSampleStyleSheet();styles.add(ParagraphStyle(name='Entry',fontName='Helvetica',fontSize=9,leading=12,spaceAfter=5,wordWrap='CJK'));styles.add(ParagraphStyle(name='Head',fontName='Helvetica-Bold',fontSize=20,leading=25,spaceAfter=14));styles.add(ParagraphStyle(name='BodyA',fontName='Helvetica',fontSize=10,leading=15,spaceAfter=10))
story=[Paragraph('Internship research evidence catalog',styles['Head']),Paragraph('TH Augsburg research internship, 16 June - 30 November 2026',styles['BodyA']),Paragraph('824 public repository files. Snapshot commit 4937f0dd4047d061ce1ea8367e8fd27e6dc23817, dated 28 October 2026. Website verification: 15 November 2026. Each entry links to the published snapshot and current GitHub file. Original attribution and scientific limitations remain with the source.',styles['BodyA']),Paragraph('<link href="https://nayeemfaisal.github.io/LLM-Wiki-Site/">Open the searchable evidence library</link>',styles['BodyA']),Paragraph('Slide evidence references',styles['Head'])]
for d in S:
 story.append(Paragraph(f"<b>Slide {d['number']}: {html.escape(d['title'].replace(chr(10),' '))}</b>",styles['Entry']))
 for url,p in zip(d['sourceURLs'],d['sources']):story.append(Paragraph(f'<link href="{html.escape(url,quote=True)}">{html.escape(p)}</link>',styles['Entry']))
story.append(PageBreak());story.append(Paragraph('Complete file index',styles['Head']))
for cat in ['Reports','Figures','Data','Documents','Code']:
 records=[r for r in e['records'] if r['category'].lower()==cat.lower()]
 story.append(Paragraph(f'{cat} ({len(records)})',styles['Head']))
 for r in records:
  p=r['path'];local='https://nayeemfaisal.github.io/LLM-Wiki-Site/'+p;git='https://github.com/Nayeemfaisal/LLM-Wiki-Site/blob/main/'+p
  story.append(Paragraph(f'<b>{html.escape(r["title"])}</b><br/>{html.escape(p)}<br/><link href="{html.escape(local,quote=True)}">Published record</link>  /  <link href="{html.escape(git,quote=True)}">GitHub source</link>',styles['Entry']))
def foot(c,doc):c.setFont('Arial',9);c.drawString(40,25,'TH Augsburg internship research evidence');c.drawRightString(555,25,str(doc.page))
SimpleDocTemplate(str(root/'documents/THA_Internship_Scientific_Evidence_Catalog.pdf'),pagesize=(595,842),rightMargin=40,leftMargin=40,topMargin=40,bottomMargin=45).build(story,onFirstPage=foot,onLaterPages=foot)
print('Evidence catalog created:',len(e['records']),'records')
