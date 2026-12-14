from pathlib import Path
import subprocess,sys,shutil,json,os
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
files=['part0.md', 'part1.md', 'part2_additions.md', 'paths_and_storage.md', 'text_processing.md', 'archives.md', 'processes.md', 'resources.md', 'permissions.md', 'networking.md', 'administration.md', 'development.md', 'scientific.md', 'shell_reference.md', 'regex_reference.md', 'technical_notes_recipes.md']
w=ROOT/'web'; w.mkdir(exist_ok=True); (w/'commands').mkdir(exist_ok=True)
shutil.copytree(ROOT/'assets',w/'assets',dirs_exist_ok=True)
for f in ['style.css','index-compact.css']:shutil.copy2(ROOT/f,w/f)
subprocess.run([sys.executable,'add_reference_blocks.py',*files],check=True)
subprocess.run(['pandoc','-f','markdown-smart','-s','--toc','--metadata','title=OpenWith Linux Reference — v1.0 Release Candidate','--metadata','lang=ko','--css=style.css',*[str(Path('generated_reference_source')/f) for f in files],'-o','web/d0-d1.html'],check=True)
subprocess.run([sys.executable,'format_html.py'],check=True)
p=w/'d0-d1.html'; doc=BeautifulSoup(p.read_text(encoding='utf8'),'html.parser')
for item in reversed(json.loads(Path('extra_figures.json').read_text())):
 h=next(h for h in doc.select('h2') if ' '.join(h.get_text().split())==item['section'])
 fig=doc.new_tag('figure',attrs={'class':'knowledge-graph review-illustration'});fig.append(doc.new_tag('img',src=item['src'],alt=item['caption']));cap=doc.new_tag('figcaption');cap.string=item['caption'];fig.append(cap);h.insert_after(fig)
pn=doc.new_tag('p',attrs={'class':'release-notice'});pn.string=Path('release_notice.txt').read_text();doc.select_one('#title-block-header').append(pn)
p.write_text(str(doc),encoding='utf8')
# refresh search text including related commands
p=w/'search-data.js'; entries=json.loads(p.read_text().strip().removeprefix('const entries = ').removesuffix(';'))
for e in entries:e['text']=BeautifulSoup((w/e['url']).read_text(),'html.parser').get_text(' ',strip=True)
p.write_text('const entries = '+json.dumps(entries,ensure_ascii=False)+';\n',encoding='utf8')
# candidate build stays separate from approved docs; never deploy automatically
(w/'.nojekyll').touch()
print('Generated candidate in source/web; run tests/check_web.py source/web before replacing docs.')
