# OpenWith Linux Reference

한국어 Linux 기술 Reference — HK Yoon / OpenWith. v1.0 Release Candidate (2026-12-14). 공개 승인 전 후보본이며 아직 배포하지 않는다.

262개 명령어, Shell, Regex, 기능별 비교, 검색, Knowledge Graph, 관련 명령어, 국제 표준과 공식 원본 자료를 제공한다. Ubuntu 24.04 LTS 기준 설명이며 이전 대표 실행 검증은 Debian 13에서 수행했다.

## 구성
- `source/`: 16개 canonical Markdown, 명령어 inventory, 참고자료와 관계 JSON, 원본 그림, 빌드 스크립트. 기존 빌드 호환성을 위해 관련 파일을 같은 디렉터리에 유지한다.
- `docs/`: 검토된 RC 정적 배포본. GitHub Pages 프로젝트 사이트의 배포 루트 후보.
- `tests/check_web.py`: 정적 HTML, 내부 링크, 검색 데이터 및 관계도 검사.
- `.github/`: 검증 워크플로 및 오류 신고 양식. 자동 배포하지 않는다.

## 로컬 검토 및 빌드
Python 3.10 이상, Pandoc, Node.js(선택: JS 구문 검사)가 필요하다. 저장소 루트에서:

```sh
python -m pip install -r requirements.txt
python tests/check_web.py docs
python source/build_web.py
python tests/check_web.py source/web
node --check docs/search.js
python -m http.server 8000 --directory docs
```

브라우저에서 http://localhost:8000/ 을 연다. 새 빌드는 `source/web/`에 생성되며 `docs/`를 자동 덮어쓰지 않는다. `prototype-archive/`는 배포 대상에서 제외한다. 승인 후에만 새 정적 결과를 docs에 반영한다. Word/PDF 재생성에 쓰인 기존 도구도 보존했으나 이번 패키지에서는 재실행하지 않았다. 전체 내부 Master는 별도로 보존한다.

## 검증 상태
내부 연결 검사 통과. 공식 URL 436개 중 21개 이전 확인 기록, 415개 미확인. Ubuntu 전체 및 전문 실행 환경, 브라우저·모바일 시각 검증, 권리 검토 미완료. 링크 접속과 원문 내용의 적합성은 서로 다른 검사이다.

## 권리
현재 배포 라이선스 미승인. `LICENSE_PENDING.md` 참조. 공개 저장소 생성, 재배포, 외부 기여 접수 및 정식 릴리즈는 권리 확인과 저자 승인 이후 진행한다.
