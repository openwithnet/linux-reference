from pathlib import Path
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
import json,sys,collections
root=Path(sys.argv[1] if len(sys.argv)>1 else 'docs').resolve()
pages={p:BeautifulSoup(p.read_text(encoding='utf8'),'html.parser') for p in root.rglob('*.html') if 'prototype-archive' not in p.parts}
ids={p:{t['id'] for t in d.select('[id]')} for p,d in pages.items()};errors=[];count=0
for p,d in pages.items():
 c=collections.Counter(t['id'] for t in d.select('[id]'));errors.extend((str(p.relative_to(root)),k,'duplicate id') for k,v in c.items() if v>1)
 for t in d.select('[href],[src]'):
  a=t.get('href',t.get('src'));u=urlsplit(a)
  if u.scheme or u.netloc:continue
  count+=1;dest=(p.parent/unquote(u.path)).resolve() if u.path else p
  if dest.is_dir():dest=dest/'index.html'
  if not dest.is_relative_to(root) or not dest.exists():errors.append((str(p.relative_to(root)),a,'missing or outside root'))
  elif u.fragment and dest in ids and unquote(u.fragment) not in ids[dest]:errors.append((str(p.relative_to(root)),a,'missing anchor'))
entries=json.loads((root/'search-data.js').read_text().strip().removeprefix('const entries = ').removesuffix(';'))
cmds={p.name for p in (root/'commands').glob('*.html')};expected={Path(e['url']).name for e in entries}
if len(entries)!=262 or len(cmds)!=262 or cmds!=expected:errors.append(('search','inventory','mismatch'))
for p,d in pages.items():
 if p.parent==root/'commands' and (not d.select_one('.command-crossrefs') or not d.select_one('.command-references')):errors.append((p.name,'sections','missing'))
combined=pages[root/'d0-d1.html'];graphs=len(combined.select('figure.knowledge-graph:not(.review-illustration)'));extra=len(combined.select('figure.review-illustration'))
if (graphs,extra)!=(8,4):errors.append(('graphs',graphs,extra))
print(json.dumps(dict(pages=len(pages),commands=len(cmds),search_entries=len(entries),local_links=count,group_graphs=graphs,extra_figures=extra,errors=errors),ensure_ascii=False,indent=2));sys.exit(bool(errors))
