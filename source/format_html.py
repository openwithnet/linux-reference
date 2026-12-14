from bs4 import BeautifulSoup
from pathlib import Path
p=Path('web/d0-d1.html');s=BeautifulSoup(p.read_text(),'html.parser')
for h in s.select('h3[id^="cmd-"]'):
 if h.select_one('.command-name'):continue
 a,b=h.get_text().split(' — ',1);h.clear();x=s.new_tag('span',attrs={'class':'command-name'});x.string=a;h.append(x);h.append('  '+b)
for a in s.select('.command-references a[href^="https://"]'):
 a['target']='_blank';a['rel']='noopener noreferrer'
p.write_text(str(s))
from html import escape
import copy
s=BeautifulSoup(p.read_text(),'html.parser');heads=s.select('h3[id^="cmd-"]')
for h in s.select('h2'):
 commands=[]
 for el in h.next_siblings:
  if getattr(el,'name',None) in ('h1','h2'):break
  if getattr(el,'name',None)=='h3' and el.get('id','').startswith('cmd-'):commands.append(el)
 if len(commands)>1:
  mini=s.new_tag('p',attrs={'class':'mini-index'});mini.append('이 절의 명령어: ')
  for i,cmd in enumerate(commands):
   if i:mini.append(' · ')
   a=s.new_tag('a',href='#'+cmd['id']);a.string=cmd.select_one('.command-name').get_text(strip=True) if cmd.select_one('.command-name') else cmd['id'][4:];mini.append(a)
  h.insert_after(mini)
# Generate independent canonical command pages from the very same heading and body source.
archive=Path('web/prototype-archive');archive.mkdir(exist_ok=True)
for old in Path('web/commands').glob('*.html'):
 if not (archive/old.name).exists(): (archive/old.name).write_text(old.read_text())
for h in heads:
 name=h['id'][4:];parts=[str(h)]
 for el in h.next_siblings:
  if getattr(el,'name',None) in ('h1','h2','h3'):break
  parts.append(str(el))
 body=''.join(parts).replace('src="assets/','src="../assets/');Path('web/commands',name+'.html').write_text(f'<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(name)} | Linux Reference</title><link rel="stylesheet" href="../style.css"><header><a href="../index.html">Linux Reference</a> · <a href="../d0-d1.html#{h["id"]}">기능별 본문에서 보기</a></header><main>{body}</main></html>')
 a=s.new_tag('a',href='commands/'+name+'.html',attrs={'class':'entry-link'});a.string='개별 명령어 보기';h.insert_after(a)
p.write_text(str(s))
links=' · '.join(f'<a href="commands/{escape(h["id"][4:])}.html">{escape(h.select_one(".command-name").get_text(strip=True) if h.select_one(".command-name") else h["id"][4:])}</a>' for h in sorted(heads,key=lambda h:h['id']))
Path('web/index.html').write_text(f'<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>OpenWith Linux Reference</title><link rel="stylesheet" href="style.css"><header>OpenWith · Open Knowledge</header><h1>Linux Reference v1.0 Release Candidate</h1><p>저자 검토용 — 미게시 작업본</p><h2>기능별 통합 본문</h2><p><a href="d0-d1.html">전체 원고 및 목차</a></p><h2>명령어 색인</h2><p>{links}</p></html>')
# Offline search: full entry text, name, functional group and curated task synonyms.
import json
synonyms={'ip':'네트워크 주소 경로 라우팅 인터페이스','ss':'포트 연결 소켓','getent':'이름 해석 DNS','curl':'HTTP API 다운로드','wget':'다운로드','ssh':'원격 접속 서버 로그인','rsync':'동기화 백업 전송','systemctl':'서비스 상태 관리','journalctl':'시스템 로그 장애','sbatch':'HPC 작업 제출','squeue':'작업 대기 상태','sacct':'작업 실행 이력','nvidia-smi':'GPU 메모리 사용률','gcc':'컴파일 C 빌드','find':'파일 찾기 검색 위치 최근 수정 대용량','locate':'파일 찾기 색인 위치','fd':'파일 찾기 검색 fdfind','grep':'문자열 찾기 로그 오류 검색','rg':'문자열 검색 ripgrep','df':'디스크 공간 용량 부족','du':'디렉터리 용량 큰 파일','tar':'압축 묶기 백업 복원','gzip':'압축 해제 gz','sha256sum':'무결성 해시 체크섬 검증','ps':'프로세스 실행 중 작업 확인','pgrep':'프로세스 찾기 PID','kill':'프로세스 종료 신호','nohup':'장시간 실행 원격 연결 종료','free':'메모리 부족 RAM','vmstat':'메모리 CPU 병목','top':'CPU 사용률 모니터링','awk':'열 필드 집계 평균','sort':'정렬 순서','uniq':'중복 제거 집계','tee':'로그 기록 저장 화면','split':'파일 나누기 분할','wait':'작업 완료 종료 상태'}
items=[]
for h in heads:
 name=h['id'][4:]; page=BeautifulSoup(Path('web/commands',name+'.html').read_text(),'html.parser');group=h.find_previous('h2');items.append(dict(name=h.select_one(".command-name").get_text(strip=True) if h.select_one(".command-name") else name,title=h.get_text(' ',strip=True),group=group.get_text(' ',strip=True) if group else '',text=page.get_text(' ',strip=True),keywords=synonyms.get(name,''),url='commands/'+name+'.html'))
Path('web/search-data.js').write_text('const entries = '+json.dumps(items,ensure_ascii=False).replace('</','<\\/')+';\n')
Path('web/search.js').write_text('''const input=document.querySelector('#query'), out=document.querySelector('#results'), count=document.querySelector('#count');
function search(){const q=input.value.trim().toLowerCase();const tokens=q.split(/\\s+/).filter(Boolean);const ranked=entries.map(e=>{const title=(e.name+' '+e.title+' '+e.keywords).toLowerCase(), all=(title+' '+e.group+' '+e.text).toLowerCase();return {e,score:(e.name===q?100:0)+(title.includes(q)?20:0)+tokens.filter(t=>title.includes(t)).length,match:tokens.every(t=>all.includes(t))};}).filter(x=>x.match).sort((a,b)=>b.score-a.score||a.e.name.localeCompare(b.e.name));count.textContent=ranked.length+'개 명령어';out.replaceChildren();for(const {e} of ranked){const li=document.createElement('li'), a=document.createElement('a'), p=document.createElement('p');a.href=e.url;a.textContent=e.title;p.textContent=e.group;li.append(a,p);out.append(li);}} input.addEventListener('input',search);search();''')
index=Path('web/index.html');html=index.read_text();html=html.replace('<h2>명령어 색인</h2>','<h2>명령어 검색</h2><label for="query">명령어 이름, 기능, 사용 목적</label><input id="query" type="search" placeholder="예: 파일 찾기, 압축, 메모리, grep" style="display:block;width:100%;box-sizing:border-box;padding:.8rem;margin:.5rem 0;border:1px solid #94a3b8;border-radius:4px;font:inherit"><p id="count" aria-live="polite"></p><ul id="results" class="search-results"></ul><script src="search-data.js"></script><script src="search.js"></script><h2>명령어 색인</h2>');index.write_text(html)

# Restore compact index layout after regenerating search data.
import subprocess, sys
Path('web/search.js').write_text(Path('web_search_template.js').read_text(encoding='utf8'),encoding='utf8')
subprocess.run([sys.executable,'build_compact_index.py'],check=True)

# Apply shared relationship metadata to both web views after generation.
subprocess.run([sys.executable, "apply_crossrefs.py"], check=True)
