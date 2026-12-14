"""Generate derived Markdown files from canonical source and references.json.
The original Markdown is not edited. Shared input for HTML and DOCX builds.
"""
from pathlib import Path
import re,json,sys
ROOT=Path(__file__).resolve().parent
refs=json.loads((ROOT/'references.json').read_text(encoding='utf-8'))
OUT=ROOT/'generated_reference_source';OUT.mkdir(exist_ok=True)
heading=re.compile(r'^### (.+?) — .*?\{#cmd-[^}]+\}\s*$',re.M)
boundary=re.compile(r'^#{1,3} ',re.M)
def boundaries(text):
 fence=None; offset=0; result=[]
 for line in text.splitlines(keepends=True):
  fm=re.match(r'^ {0,3}(`{3,}|~{3,})',line)
  if fm:
   mark=fm.group(1)
   if fence is None: fence=mark
   elif mark[0]==fence[0] and len(mark)>=len(fence) and not line[fm.end():].strip(): fence=None
  elif fence is None and boundary.match(line): result.append(offset)
  offset+=len(line)
 return result
seen=[]
for arg in sys.argv[1:]:
 src=ROOT/arg;text=src.read_text(encoding='utf-8');edits=[]; bounds=boundaries(text)
 for m in heading.finditer(text):
  name=m.group(1).strip('` ')
  if name not in refs:raise ValueError(name)
  end=next((b for b in bounds if b>=m.end()),len(text))
  v=refs[name]; lines=['','::: {.command-references}', '**원본 문서 및 참고자료**','']
  for r in v['links']:
   status='확인' if r['status'].startswith('verified') else '개별 링크 확인 예정'
   if r['label']=='Ubuntu 24.04 매뉴얼 색인': status='공식 색인'
   lines.append(f'- [{r["label"]}]({r["url"]}) — {r["description"]} ({status})')
  lines += ['',f'설치 환경에서 직접 확인: `{v["local_help"]}`','',':::', '', '']
  edits.append((end,'\n'.join(lines)));seen.append(name)
 for end,s in reversed(edits):text=text[:end]+s+text[end:]
 (OUT/arg).write_text(text,encoding='utf-8')
assert len(seen)==len(set(seen))==len(refs),(len(seen),len(set(seen)),len(refs))
print(f'Generated reference blocks for {len(seen)} entries')
