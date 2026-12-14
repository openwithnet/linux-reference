from pathlib import Path
from bs4 import BeautifulSoup
import json, html, re
R=json.loads(Path('crossrefs.json').read_text()); w=Path('web'); p=w/'d0-d1.html'; s=BeautifulSoup(p.read_text(),'html.parser'); H={h.select_one('.command-name').get_text(strip=True):h for h in s.select('h3[id^=cmd-]')}; assert set(H)==set(R)
for old in s.select('.command-crossrefs, figure.knowledge-graph'): old.decompose()
# Named, curated concept diagrams: spokes represent roles, not causal transitions.
G=[('파일 접근 권한의 이해','파일의 소유권과 접근 권한',[('chown','소유 사용자·그룹 변경'),('chgrp','소유 그룹 변경'),('chmod','기본 권한 변경'),('ls · stat','변경 결과 조회'),('getfacl · setfacl','ACL 조회·설정'),('id · umask','실행 주체·생성 권한')]),('파일 탐색 — 색인과 직접 탐색','파일 탐색 방식',[('find','조건 기반 직접 탐색'),('fd','간편한 직접 탐색'),('locate','색인 기반 검색'),('updatedb','색인 갱신')]),('문자열 검색과 필터링','패턴 검색과 텍스트 처리',[('grep · rg','패턴 검색'),('zgrep','압축 텍스트 검색'),('sed','행 편집·치환'),('awk','필드 처리·계산'),('sort · uniq','정렬·중복 집계')]),('저장 공간과 장치 조회','저장장치와 파일시스템 관찰',[('lsblk','블록 장치'),('findmnt','마운트 관계'),('df','파일시스템 용량'),('du','파일별 사용량'),('lsof','열린 파일 조사')]),('프로세스 관찰','프로세스의 관찰과 제어',[('ps · pstree','상태와 계층'),('pgrep · pidof','PID 탐색'),('top · htop','지속 관찰'),('kill · pkill','Signal 전달')]),('네트워크 장애 진단','네트워크 진단의 관찰 대상',[('getent · dig','이름 해석'),('ip','주소·경로'),('ping · mtr','도달성·경로 조사'),('ss','Socket 상태'),('curl · ssh','응용 수준 응답')]),('소스코드에서 실행 파일까지','빌드 및 실행 파일 분석',[('gcc · clang','컴파일'),('ld · ar','링크·아카이브'),('pkg-config','빌드 옵션 조회'),('make · cmake','빌드 자동화'),('readelf · nm','바이너리 분석')]),('HPC 자원 요청 및 상태 확인','HPC 작업 수명주기',[('sbatch · salloc','자원·작업 요청'),('srun','작업 실행'),('squeue · sinfo','작업·자원 관찰'),('sacct','실행 기록'),('scancel','작업 취소')])]
A=Path('assets'); W=w/'assets'; A.mkdir(exist_ok=True); W.mkdir(exist_ok=True)
for i,(section,center,nodes) in enumerate(G,1):
 name=f'knowledge-graph-{i:02}.svg'; rows=(len(nodes)+1)//2; height=100+rows*78; esc=html.escape
 svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{height}" viewBox="0 0 760 {height}"><rect width="760" height="{height}" fill="white"/><g font-family="Noto Sans CJK KR, NanumGothic, sans-serif">']
 for j,(cmd,desc) in enumerate(nodes):
  x=12 if j%2==0 else 448;y=88+(j//2)*78; end=x+300 if j%2==0 else x; svg.append(f'<path d="M380 62 V{y+28} H{end}" fill="none" stroke="#94a3b8"/>');svg.append(f'<rect x="{x}" y="{y}" width="300" height="56" rx="5" fill="#e7f0fa" stroke="#8fa9c2"/><text x="{x+150}" y="{y+22}" text-anchor="middle" font-size="16" font-weight="bold" fill="#0055b3">{esc(cmd)}</text><text x="{x+150}" y="{y+43}" text-anchor="middle" font-size="13" fill="#111">{esc(desc)}</text>')
 svg.append(f'<rect x="180" y="8" width="400" height="54" rx="5" fill="#243b53"/><text x="380" y="41" text-anchor="middle" font-size="17" font-weight="bold" fill="white">{esc(center)}</text></g></svg>'); data=''.join(svg); (A/name).write_text(data);(W/name).write_text(data)
 h=next(h for h in s.select('h2') if ' '.join(h.get_text().split())==section); fig=s.new_tag('figure',attrs={'class':'knowledge-graph'}); im=s.new_tag('img',src='assets/'+name,alt=center);fig.append(im); cap=s.new_tag('figcaption');cap.string='관계도. '+center+' — 각 도구가 담당하는 역할을 나타낸다.';fig.append(cap);h.insert_after(fig)
# links target canonical command anchor in combined view, independent page in separate view
for n,h in H.items():
 slug=h['id'][4:]; page=w/'commands'/f'{slug}.html'; q=BeautifulSoup(page.read_text(),'html.parser')
 for old in q.select('.command-crossrefs, figure.knowledge-graph'): old.decompose()
 for doc,root,ind in [(s,h,False),(q,q.select_one('main'),True)]:
  box=doc.new_tag('section',attrs={'class':'command-crossrefs'}); title=doc.new_tag('strong');title.string='관련 명령어';box.append(title);ul=doc.new_tag('ul');box.append(ul)
  for r in R[n]:
   li=doc.new_tag('li'); a=doc.new_tag('a',href=(H[r['target']]['id'][4:]+'.html' if ind else '#'+H[r['target']]['id']));a.string=r['target'];li.append(a);li.append(' — '+r['description']); ul.append(li)
  # preserve group link even where comparison is not yet present
  sec=h.find_previous('h2'); a=doc.new_tag('a',href=('../d0-d1.html#' if ind else '#')+sec['id']);a.string='관련 기능별 본문 보기';box.append(a)
  if ind:
   ref=root.select_one('.command-references');ref.insert_before(box) if ref else root.append(box)
  else:
   ref=next((el for el in h.next_siblings if getattr(el,'name',None) and 'command-references' in el.get('class',[])),None);assert ref is not None,n;ref.insert_before(box)
 page.write_text(str(q))
p.write_text(str(s)); print('pages',len(H),'graphs',len(G))
