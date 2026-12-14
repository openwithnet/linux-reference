from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt,RGBColor
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
p='review.docx';d=Document(p)
def shade(para,fill):
 pr=para._p.get_or_add_pPr(); el=OxmlElement('w:shd');el.set(qn('w:fill'),fill);pr.append(el)
for s in d.styles:
 if s.type==1:
  s.font.name='Noto Sans CJK KR';s.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Noto Sans CJK KR')
  if s.name.startswith('Heading'):s.font.color.rgb=RGBColor.from_string('111111')
for para in d.paragraphs:
 t=para.text
 if para.style.name=='Heading 1':para.paragraph_format.page_break_before=True
 if para._p.xpath('.//w:drawing'):para.paragraph_format.keep_with_next=True
 if para.style.name=='Heading 3' and ' — ' in t and t.split(' — ')[0].isascii() and ' ' not in t.split(' — ')[0]:
  a,b=t.split(' — ',1)
  for r in para.runs:r.text=''
  r=para.add_run(a);r.bold=True;r.font.name='DejaVu Sans Mono';r.font.size=Pt(18);r.font.color.rgb=RGBColor.from_string('0055B3')
  r=para.add_run('  '+b);r.font.size=Pt(11);r.font.color.rgb=RGBColor.from_string('111111');r.bold=True
  shade(para,'E7F0FA');para.paragraph_format.space_before=Pt(14);para.paragraph_format.space_after=Pt(8);para.paragraph_format.keep_with_next=True
 if para.style.name=='Source Code':
  shade(para,'F3F5F7')
  for r in para.runs:r.font.color.rgb=RGBColor.from_string('0055B3')
 if len(para.runs)==1 and para.runs[0].bold and len(t)<60:para.paragraph_format.keep_with_next=True
for el in list(d.element.body):
 if el.tag==qn('w:sdt'):
  for title in ['목차 — 현재 집필 범위']+[x.text for x in d.paragraphs if x.style.name in ('Heading 1','Heading 2')]:
   q=OxmlElement('w:p');el.addprevious(q);para=Paragraph(q,d._body);para.add_run(title).font.size=Pt(10);para.paragraph_format.space_after=Pt(2)
  el.getparent().remove(el)
d.core_properties.author='HK Yoon';d.save(p)
# Add linked section mini-indexes and stable bookmarks for command entries.
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.shared import RGBColor,Pt
import re
D=Document(p)
def insert_before(target,text=''):
 e=OxmlElement('w:p');target._p.addprevious(e);q=Paragraph(e,D._body);q.add_run(text);return q
def link(q,anchor,text):
 h=OxmlElement('w:hyperlink');h.set(qn('w:anchor'),anchor);r=OxmlElement('w:r');rp=OxmlElement('w:rPr');co=OxmlElement('w:color');co.set(qn('w:val'),'0055B3');rp.append(co);r.append(rp);t=OxmlElement('w:t');t.text=text;r.append(t);h.append(r);q._p.append(h)
def bookmark(q,i,name):
 a=OxmlElement('w:bookmarkStart');a.set(qn('w:id'),str(i));a.set(qn('w:name'),name);b=OxmlElement('w:bookmarkEnd');b.set(qn('w:id'),str(i));q._p.insert(1 if q._p.pPr is not None else 0,a);q._p.append(b)
paras=list(D.paragraphs);groups=[];group=None;commands=[]
for i,q in enumerate(paras):
 if q.style.name in ('Heading 1','Heading 2'):
  group=[q,[]] if q.style.name=='Heading 2' else None
  if group:groups.append(group)
 if q.style.name=='Heading 3' and len(q.runs)>1 and q.runs[-2].font.color.rgb==RGBColor.from_string('0055B3'):
  name=q.runs[-2].text.strip();anchor='ref_'+re.sub(r'[^a-zA-Z0-9_]','_',name);bookmark(q,10000+i,anchor);commands.append((name,anchor));
  if group:group[1].append((name,anchor))
  q.paragraph_format.space_before=Pt(16)
  pr=q._p.get_or_add_pPr();border=OxmlElement('w:pBdr');top=OxmlElement('w:top');top.set(qn('w:val'),'single');top.set(qn('w:sz'),'4');top.set(qn('w:color'),'B8CCE0');top.set(qn('w:space'),'4');border.append(top);pr.append(border)
for q,entries in groups:
 if len(entries)<2:continue
 e=OxmlElement('w:p');q._p.addnext(e);x=Paragraph(e,D._body);x.add_run('이 절의 명령어:  ').bold=True
 for j,(name,anchor) in enumerate(entries):
  if j:x.add_run('  ·  ')
  link(x,anchor,name)
 shade(x,'F3F5F7');x.paragraph_format.space_after=Pt(8);x.paragraph_format.keep_with_next=True
# use explicit styles for shell input and plain-text output, inferred from first token only for older blocks.
for q in D.paragraphs:
 if q.style.name=='Source Code':
  t=q.text.strip();first=t.split()[0] if t else ''
  is_input=first in {'printf','grep','rg','zgrep','tr','sed','awk','cut','paste','join','column','sort','uniq','wc','find','ls','cp','mv','rm','bash','false','set','export','name=\'sample','sample=RNA01','import','for','type','cat','head','tail','gzip','LC_ALL=C','mkdir','cd','pwd','touch','ln','df','du','lsblk','findmnt','file','basename','dirname','realpath','readlink','cmp','diff','comm','patch','locate','fdfind','split','tee','tar','bzip2','xz','zstd','cksum','md5sum','sha256sum','ps','pstree','pgrep','pkill','top','kill','jobs','bg','fg','wait','nohup','free','vmstat','sleep','nice','renice','ionice','taskset','killall','disown','tmux','screen','htop','iostat','pidstat','lsof','pmap','uptime','id','whoami','groups','who','w','passwd','chmod','chown','chgrp','umask','getfacl','setfacl','sudo','su'} or first.startswith('$')
  if not is_input:
   for r in q.runs:r.font.color.rgb=RGBColor.from_string('333333')
 if q.text.strip() in ('주의사항','핵심 개념') and len(q.text)<12:
  shade(q,'FFF7ED' if '주의' in q.text else 'F1F7F2')
  for r in q.runs:r.font.color.rgb=RGBColor.from_string('B45309' if '주의' in q.text else '166534')
q=D.add_paragraph('명령어 색인 — 현재 집필 범위');q.style=next(s for s in D.styles if s.style_id=='Heading1');q.paragraph_format.page_break_before=True
ordered=sorted(set(commands))
for k in range(0,len(ordered),6):
 q=D.add_paragraph()
 for j,(name,anchor) in enumerate(ordered[k:k+6]):
  if j:q.add_run('   ·   ')
  link(q,anchor,name)
 q.paragraph_format.space_after=Pt(6)
# Running title and page number, with restrained gray typography.
from docx.enum.text import WD_ALIGN_PARAGRAPH
for section in D.sections:
 h=section.header.paragraphs[0];h.text='OpenWith  |  Linux Reference v1.0 — Release Candidate';h.alignment=WD_ALIGN_PARAGRAPH.RIGHT
 for r in h.runs:r.font.size=Pt(9);r.font.color.rgb=RGBColor.from_string('64748B')
 f=section.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.RIGHT;f.add_run('HK Yoon · OpenWith   |   ').font.size=Pt(9)
 r=f.add_run();field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');r._r.addnext(field)
 for r in f.runs:r.font.color.rgb=RGBColor.from_string('64748B')
for q in D.paragraphs:
 if q.style.name=='Source Code':q.paragraph_format.keep_together=True
for t in D.tables:
 if t.rows:
  trPr=t.rows[0]._tr.get_or_add_trPr();trPr.append(OxmlElement('w:tblHeader'))
D.save(p)
