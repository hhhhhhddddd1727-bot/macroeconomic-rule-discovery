"""Typeset the editable manuscript offline with Pandoc's AST and ReportLab."""
import argparse, hashlib, html, io, json, os, re, subprocess
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR','/tmp/macro_report_mpl')
import matplotlib
matplotlib.use('Agg')
from matplotlib.mathtext import math_to_image
from PIL import Image as Pillow
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Image, Spacer, KeepTogether, HRFlowable
R=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser();a.add_argument('--output',type=Path,default=R/'paper/research-paper.pdf')
a.add_argument('--fontdir',type=Path,default=Path('/usr/share/fonts/truetype/dejavu'))
args=a.parse_args()
build=R/'build'/'pdf';build.mkdir(parents=True,exist_ok=True)
ast=json.loads(subprocess.run(['pandoc','paper/manuscript/manuscript.md','--from=markdown+tex_math_single_backslash','-t','json'],cwd=R,stdout=subprocess.PIPE,check=True).stdout)
for name,file in [('Serif','DejaVuSerif'),('SerifB','DejaVuSerif-Bold'),('SerifI','DejaVuSerif-Italic'),('SerifBI','DejaVuSerif-BoldItalic'),('Sans','DejaVuSans'),('SansB','DejaVuSans-Bold')]:
 pdfmetrics.registerFont(TTFont(name,str(args.fontdir/(file+'.ttf'))))
pdfmetrics.registerFontFamily('Serif',normal='Serif',bold='SerifB',italic='SerifI',boldItalic='SerifBI')
pdfmetrics.registerFontFamily('Sans',normal='Sans',bold='SansB')
navy=colors.HexColor('#163954'); dark=colors.HexColor('#172737');muted=colors.HexColor('#486071');pale=colors.HexColor('#eef4f8');line=colors.HexColor('#d0dce4')
W=486
def style(n,**kwargs):return ParagraphStyle(n,**kwargs)
sty={
 'title':style('title',fontName='SansB',fontSize=24,leading=29,textColor=navy,spaceAfter=10),
 'subtitle':style('subtitle',fontName='Sans',fontSize=12,leading=17,textColor=muted,spaceAfter=12),
 'meta':style('meta',fontName='Sans',fontSize=9,leading=13,textColor=muted,spaceAfter=9),
 'abstract':style('abstract',fontName='Serif',fontSize=9.4,leading=15.5,textColor=dark),
 'h1':style('h1',fontName='SansB',fontSize=15.0,leading=18.5,spaceBefore=15,spaceAfter=6,textColor=navy,keepWithNext=True),
 'h2':style('h2',fontName='SansB',fontSize=11,leading=15,spaceBefore=11,spaceAfter=4,textColor=navy,keepWithNext=True),
 'p':style('p',fontName='Serif',fontSize=9.6,leading=15,textColor=dark,spaceAfter=7,allowWidows=0,allowOrphans=0),
 'li':style('li',fontName='Serif',fontSize=8.8,leading=13.5,textColor=dark,leftIndent=12,firstLineIndent=-10,spaceAfter=5),
 'cap':style('cap',fontName='Sans',fontSize=8,leading=12,textColor=muted,spaceAfter=8),
 'th':style('th',fontName='SansB',fontSize=8,leading=11,textColor=colors.white),
 'td':style('td',fontName='Sans',fontSize=7.9,leading=11.6,textColor=dark),
}
def mathfile(s,size):
 s=' '.join(s.split())
 key=hashlib.sha256(f'{size}:{s}'.encode()).hexdigest()[:14]
 f=build/f'math_{key}.png'
 if not f.exists():
  from matplotlib.font_manager import FontProperties
  s=s.replace(r'\begin{aligned}','').replace(r'\end{aligned}','').replace(r'\tfrac',r'\frac')
  math_to_image('$'+s+'$',str(f),prop=FontProperties(size=size,math_fontfamily='dejavuserif'),dpi=216,format='png',color='#183448')
 im=Pillow.open(f);w,h=im.size
 return f,w/3,h/3
def esc(s):return html.escape(s.replace('–','–').replace('‑','-'))
def inline(seq,images=True):
 v=[]
 for item in seq:
  t=item['t'];c=item.get('c')
  if t=='Str':v.append(esc(c))
  elif t in ('Space','SoftBreak'):v.append(' ')
  elif t=='LineBreak':v.append('<br/>')
  elif t in ('Emph','Strong'):
   tag='i' if t=='Emph' else 'b';v.append(f'<{tag}>'+inline(c,images)+f'</{tag}>')
  elif t=='Code':v.append(esc(c[-1]))
  elif t=='Link':v.append('<link href="'+html.escape(c[-1][0],quote=True)+'" color="#23618a">'+inline(c[1],images)+'</link>')
  elif t=='Math':
   if images:
    f,w,h=mathfile(c[1],9.7)
    v.append(f'<img src="{f}" width="{w:.1f}" height="{h:.1f}" valign="-2.4"/>')
   else:v.append(esc(c[1]))
  elif t in ('Superscript','Subscript'):
    tag='super' if t=='Superscript' else 'sub';v.append(f'<{tag}>'+inline(c,images)+f'</{tag}>')
  elif t=='Quoted':v.append('“'+inline(c[1],images)+'”')
  else:raise ValueError(('unhandled inline',t))
 return ''.join(v)
def p(text,s='p'):return Paragraph(text,sty[s])
def meta(n):
 v=ast['meta'][n];j=v.get('c')
 if v['t']=='MetaInlines':return inline(j)
 if v['t']=='MetaBlocks':return ' '.join(inline(b['c']) for b in j)
 raise ValueError(n)
story=[HRFlowable(width='100%',thickness=4,color=navy,spaceAfter=16),
       p(meta('title'),'title'),p(meta('subtitle'),'subtitle'),p(meta('projectlead')+' &nbsp;|&nbsp; '+meta('date'),'meta')]
abs_tbl=Table([[p('<b>ABSTRACT</b><br/>'+meta('abstract'),'abstract')]],colWidths=[W])
abs_tbl.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),pale),('LINEBEFORE',(0,0),(0,-1),3,navy),
 ('LEFTPADDING',(0,0),(-1,-1),14),('RIGHTPADDING',(0,0),(-1,-1),14),('TOPPADDING',(0,0),(-1,-1),11),('BOTTOMPADDING',(0,0),(-1,-1),11)]))
story.append(abs_tbl);story.append(Spacer(1,5))
fig_n=0;table_n=0;section=0
for b in ast['blocks']:
 t=b['t'];c=b['c']
 if t=='Header':
  if c[0]==1:section+=1
  story.append(p(f'{section}. &nbsp;'+inline(c[2]) if c[0]==1 else inline(c[2]),'h1' if c[0]==1 else 'h2'))
 elif t in ('Para','Plain'):
  if len(c)==1 and c[0]['t']=='Math' and c[0]['c'][0]['t']=='DisplayMath':
   f,w,h=mathfile(c[0]['c'][1],12.3);w0=min(w,W*.95)
   im=Image(str(f),width=w0,height=h*(w0/w));im.hAlign='CENTER'
   story.extend([Spacer(1,4),im,Spacer(1,8)])
  else:story.append(p(inline(c)))
 elif t=='BulletList':
  for item in c:
   story.append(p('• &nbsp; '+' '.join(inline(v['c']) for v in item if v['t'] in ('Para','Plain')),'li'))
 elif t=='Figure':
  fig_n+=1;im=c[2][0]['c'][0];fn=R/im['c'][2][0]
  iw,ih=Pillow.open(fn).size;im=Image(str(fn),width=W*.99,height=W*.99*ih/iw);im.hAlign='CENTER'
  cap=' '.join(inline(v['c']) for v in c[1][1])
  story.append(KeepTogether([Spacer(1,8),im,p(f'<b>Figure {fig_n}.</b> '+cap,'cap')]))
 elif t=='Table':
  table_n+=1
  head=c[3][1];body=[j for group in c[4] for j in group[3]]
  rows=[[p(' '.join(inline(x['c']) for x in cell[4]),'th' if k==0 else 'td') for cell in row[1]] for k,row in enumerate(head+body)]
  widths=[.24,.43,.15,.18] if len(rows[0])==4 else [.29,.14,.15,.15,.27]
  assert len(widths)==len(rows[0])
  tab=Table(rows,colWidths=[w*W for w in widths],repeatRows=1,hAlign='LEFT')
  tab.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),navy),('ROWBACKGROUNDS',(0,1),(-1,-1),[pale,colors.white]),
   ('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
   ('LINEBELOW',(0,-1),(-1,-1),.5,line)]))
  captions=['Forecast evaluation samples','Mean absolute error and paired improvement intervals','Training coefficient diagnostics']
  cap=p(f'<b>Table {table_n}.</b> '+captions[min(table_n-1,len(captions)-1)],'cap')
  story.append(KeepTogether([cap,tab,Spacer(1,8)]))
 else:raise ValueError(('unhandled block',t))
def layout(canv,doc):
 canv.saveState();w,h=letter
 canv.setStrokeColor(line);canv.line(63,48,w-63,48)
 canv.setFont('Sans',7.3);canv.setFillColor(muted)
 canv.drawString(63,33,'MACROECONOMIC RULE DISCOVERY   /   RESEARCH RELEASE V0.1.1')
 canv.drawRightString(w-63,33,str(doc.page))
 canv.restoreState()
target=args.output.resolve();target.parent.mkdir(parents=True,exist_ok=True)
doc=SimpleDocTemplate(str(target),pagesize=letter,leftMargin=63,rightMargin=63,topMargin=52,bottomMargin=64,title='A Benchmark Test of Four Simple Macroeconomic Forecasting Rules',author='Macroeconomic Rule Discovery research project')
doc.build(story,onFirstPage=layout,onLaterPages=layout)
print(target)
