from pathlib import Path
import re,json,subprocess,html
from bs4 import BeautifulSoup
import cairosvg
files='part0.md part1.md part2_additions.md paths_and_storage.md text_processing.md archives.md processes.md resources.md permissions.md networking.md administration.md development.md scientific.md shell_reference.md regex_reference.md technical_notes_recipes.md'.split()
subprocess.run(['python','add_reference_blocks.py',*files],check=True)
refs=json.loads(Path('crossrefs.json').read_text()); web=BeautifulSoup(Path('web/d0-d1.html').read_text(),'html.parser')
heads={h.select_one('.command-name').get_text(strip=True):h['id'] for h in web.select('h3[id^=cmd-]')}
graphs={f.find_previous('h2').get_text(strip=True):f.img['src'] for f in web.select('figure.knowledge-graph:not(.review-illustration)')}
for section,svg in graphs.items():cairosvg.svg2png(url=svg,write_to=svg.replace('.svg','.png'),scale=1.7)
# Extra diagrams use the original explanation, with explicit distinction of streams/roles.
def diagram(name,title,rows):
    w=900; h=80+len(rows)*72; parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><rect width="100%" height="100%" fill="white"/><g font-family="Noto Sans CJK KR, sans-serif"><rect x="20" y="12" width="860" height="44" rx="6" fill="#243b53"/><text x="450" y="40" font-size="20" text-anchor="middle" fill="white">{html.escape(title)}</text>']
    for i,(a,b) in enumerate(rows):
        y=70+i*72;parts.append(f'<rect x="20" y="{y}" width="390" height="55" rx="5" fill="#e7f0fa" stroke="#8fa9c2"/><rect x="490" y="{y}" width="390" height="55" rx="5" fill="#f3f5f7" stroke="#94a3b8"/><path d="M410 {y+27} H490" stroke="#64748b" stroke-width="2"/><text x="215" y="{y+34}" font-size="17" text-anchor="middle" fill="#0055b3">{html.escape(a)}</text><text x="685" y="{y+34}" font-size="17" text-anchor="middle" fill="#111">{html.escape(b)}</text>')
    parts.append('</g></svg>');p=Path('assets')/(name+'.svg');p.write_text(''.join(parts));cairosvg.svg2png(url=str(p),write_to=str(p.with_suffix('.png')),scale=1.7)
diagram('review-redirection','리다이렉션은 왼쪽에서 오른쪽으로 처리한다',[('> out.log 2>&1','stdout·stderr → out.log'),('2>&1 > out.log','stdout → out.log'),('위 두 번째 표현의 stderr','기존 stdout 대상 (예: 터미널)')])
diagram('review-encoding','A와 줄바꿈의 바이트 표현',[('UTF-8','41 0A  (2 bytes)'),('UTF-16LE','41 00 0A 00  (4 bytes)'),('iconv / od','표현 변환 / 바이트 관찰')])
diagram('review-debug-layers','소프트웨어 분석 계층과 도구',[('소스코드','gcc · clang · shellcheck'),('ELF / Symbol / 기계 명령','readelf · nm · objdump'),('변수 / 함수 / 호출 스택','gdb'),('라이브러리 / System Call','ltrace · strace'),('CPU / 성능 이벤트','perf · mpstat')])
diagram('review-pkgconfig','라이브러리 빌드 옵션의 전달',[('zlib.pc → pkg-config --cflags','헤더 경로와 컴파일 옵션'),('zlib.pc → pkg-config --libs','라이브러리와 링크 옵션'),('gcc + 두 종류의 옵션','컴파일 및 링크')])
extras={'파일 디스크립터와 리다이렉션의 순서':('review-redirection','리다이렉션의 처리 순서'),'소스코드에서 실행 파일까지':('review-debug-layers','프로그램 분석 계층과 도구')}
# Place command-focused diagrams with the functional overview instead of every isolated page.
for h in web.select('h3[id^=cmd-]'):
    if h['id'] in ('cmd-iconv','cmd-pkg-config'):
        sec=h.find_previous('h2').get_text(strip=True); extras[sec]=('review-encoding' if h['id']=='cmd-iconv' else 'review-pkgconfig','문자와 바이트 표현' if h['id']=='cmd-iconv' else '라이브러리 빌드 옵션의 전달') if sec not in extras else extras[sec]
# pkg-config shares the development introduction with the debugging diagram: insert both there.
extra_sections={k:[v] for k,v in extras.items()};extra_sections.setdefault('소스코드에서 실행 파일까지',[]).append(('review-pkgconfig','라이브러리 빌드 옵션의 전달'))
seen=set(); count=0
for f in files:
    p=Path('generated_reference_source')/f; s=p.read_text();out=[]; current=None
    for line in s.splitlines(keepends=True):
        m=re.match(r'^### (.+?) — .*?\{#cmd-[^}]+\}',line)
        if m: current=m.group(1).strip('` ')
        if line.strip()=='::: {.command-references}' and current:
            out.append('**관련 명령어**\n\n');out.append(' · '.join(f'[{r["target"]}](#{heads[r["target"]]}) — {r["description"]}' for r in refs[current])+'\n\n');count+=1
        out.append(line)
        if line.startswith('## '):
            key=line[3:].strip()
            if key in graphs:
                out.append(f'\n![관계도. {key}]({graphs[key].replace(".svg",".png")}){{width=94%}}\n\n');seen.add(key)
            for name,caption in extra_sections.get(key,[]):out.append(f'\n![그림. {caption}](assets/{name}.png){{width=94%}}\n\n')
    p.write_text(''.join(out))
assert count==262 and len(seen)==8,(count,seen)
Path('review_status.md').write_text('''# 저자 검토 안내\n\nOpenWith Linux Reference — v1.0 Release Candidate. 기준 환경은 Ubuntu 24.04 LTS이며, 실행 검증 기록은 Debian 13에서 수행한 대표 테스트를 포함한다. 모든 명령어 및 옵션의 Ubuntu 동작이 검증된 것은 아니다. 외부 URL은 기존 확인 상태를 유지하며 개별 확인 예정 표시가 있는 자료는 미검증이다. HPC, GPU, 관리자 권한 및 전문 도구 실습은 실행 환경에 따라 별도의 검증이 필요하다. 저자 검토 후 공개 준비 후보본이며, 최종 게시 전 검증이 필요하다.\n\n''')
subprocess.run(['pandoc','-f','markdown-smart','-s','--toc','--metadata','title=OpenWith Linux Reference — v1.0 Release Candidate','--metadata','lang=ko-KR','review_status.md',*[str(Path('generated_reference_source')/f) for f in files],'-o','review.docx'],check=True)
subprocess.run(['python','format_review.py'],check=True)
print('built',count,'crossrefs,',len(seen),'group graphs')
