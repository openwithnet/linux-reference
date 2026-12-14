# Part I. Linux와 Shell의 기초

## 명령어 해석과 실행 환경

동일한 이름의 명령이라도 Alias, Function, Built-in, 외부 실행 파일 중 무엇이 선택되는지에 따라 실제 동작이 달라진다. Bash에서 `type`은 이름이 어떻게 해석되는지 알려 주며 `command -v`는 명령을 찾았는지 확인할 때 편리하다. `which`는 일반적으로 PATH에서 실행 파일을 탐색하는 외부 도구이며 Shell 내부의 모든 해석 규칙을 반영하지 않는다.

### type — 명령어 해석 유형 확인 {#cmd-type}

`type` (Bash built-in)

현재 Shell의 명령 이름 해석 결과를 조사한다.

Shell은 명령 위치의 별칭을 구문 분석 과정에서 확장할 수 있고, 함수와 built-in 및 PATH상의 실행 파일을 구분한다. 해시된 경로도 영향을 줄 수 있다. `type`은 현재 Shell 문맥을 관찰한다.

**사용 형식**

`type [-afptP] name ...`

**예제**

```bash
type -t cd
type -t ls
```

깨끗한 Bash에서 `builtin`, `file`이 각각 출력된다. 사용자 설정에서 ls가 alias라면 결과가 다를 수 있다.

**주요 옵션 및 Expression**

`-a`: 발견되는 모든 위치와 유형. `-t`: alias, keyword, function, builtin, file 중 해당 유형. `-P`: PATH에서 실행 파일 탐색을 강제.

**실무 활용**

`type -a python python3`으로 환경별 실행 파일을 조사한다. Python 가상 환경 활성화 전후 PATH가 달라질 수 있다.

**다른 명령어와의 조합**

`command -v python3`으로 찾은 경로와 `python3 --version`의 결과를 함께 기록한다.

**흔히 발생하는 오류**

다른 Shell에서 실행된 `type` 결과는 현재 대화형 Shell의 alias 및 function을 반영하지 않을 수 있다.

**주의사항**

조회 전용이다. 출력된 경로의 프로그램이 신뢰할 만한지는 별도 확인한다.

**구현 및 호환성**

Bash 옵션 기준. POSIX 및 다른 Shell의 옵션은 차이가 있다.

**관련 명령어**

`command`, `which`, `whereis`, `hash`, `alias`.

**공식 참고자료**

https://www.gnu.org/software/bash/manual/

## 작업 디렉터리와 경로 이동

상대 경로는 현재 작업 디렉터리를 기준으로 해석한다. `pwd`는 현재 위치를 확인하고 `cd`는 그 위치를 변경한다. 파일 목록을 관찰하는 `ls`는 Part II에서 함께 다룬다. 세 명령은 파일 작업의 출발점이며, 위치를 확인한 뒤 변경 작업을 수행하는 습관이 중요하다.

| 작업 | 명령어 | 예제 |
|---|---|---|
| 현재 위치 확인 | `pwd` | `pwd -P` |
| 작업 위치 변경 | `cd` | `cd ..` |
| 주변 파일 확인 | `ls` | `ls -la` |

### pwd — 현재 작업 디렉터리 확인 {#cmd-pwd}

`pwd` — print working directory.

현재 작업 디렉터리 경로를 출력한다.

현재 작업 디렉터리(CWD)는 프로세스의 상태이다. 상대 경로를 해석하는 기준이며 논리 경로와 심볼릭 링크를 해소한 물리 경로는 다를 수 있다.

**사용 형식**

`pwd [-L|-P]`

**예제**

`pwd`로 현재 위치를 확인한다.

**주요 옵션 및 Expression**

`-L`: 논리 경로. `-P`: 심볼릭 링크를 해소한 물리 경로.

**실무 활용**

`pwd -P`로 연구 데이터 경로의 실제 위치를 확인한다.

**다른 명령어와의 조합**

`printf 'working directory: %s\n' "$(pwd -P)"`를 실행 로그에 기록한다.

**흔히 발생하는 오류**

`pwd`는 실행 중인 스크립트 파일의 저장 디렉터리를 의미하지 않는다. 호출자의 작업 디렉터리가 기준이다.

**주의사항**

조회 전용. 경로 로그를 공개하기 전 사용자 이름 등 민감한 정보가 들어 있는지 확인한다.

**구현 및 호환성**

Bash built-in 및 GNU 외부 명령이 존재하며 기본 옵션 차이가 있을 수 있으므로 `-L`/`-P`를 명시한다.

**관련 명령어**

`cd`, `realpath`, `readlink`, `type`.

**공식 참고자료**

https://www.gnu.org/software/coreutils/manual/ 및 Bash Reference Manual.

### cd — 작업 디렉터리 변경 {#cmd-cd}

`cd` — change directory (Shell built-in).

현재 Shell의 작업 디렉터리를 변경한다.

CWD는 프로세스별로 존재한다. 자식 프로세스의 CWD 변경은 부모 Shell을 변경하지 않는다. 스크립트 내부에서 `cd`한 결과도 호출한 Shell의 CWD에 일반적으로 영향을 주지 않는다.

**사용 형식**

`cd [-L|-P] [directory]`

**예제**

`cd data`는 현재 위치 아래 data 디렉터리로 이동한다. `cd ..`는 상위 위치로 이동한다.

**주요 옵션 및 Expression**

`-L`: 논리 경로. `-P`: 물리 경로. 인수 없음: HOME 사용. `cd -`: 이전 작업 디렉터리(OLDPWD)로 이동.

**실무 활용**

`cd "sample data"`처럼 공백이 있는 경로를 인용한다.

**다른 명령어와의 조합**

```bash
(cd data && pwd)
pwd
```

괄호는 subshell을 만든다. 첫 출력은 data의 경로, 두 번째 출력은 부모 Shell의 경로이다.

**흔히 발생하는 오류**

`cd` 실패 이후 상대 경로로 파일을 처리하면 예상하지 못한 위치에 접근할 수 있다. `cd data || exit 1`처럼 실패를 처리한다(스크립트 문맥에서).

**주의사항**

파일 작업 전에 `pwd`를 확인한다. `CDPATH` 설정에 따라 상대 경로 탐색이 달라질 수 있다.

**구현 및 호환성**

Bash 및 POSIX Shell의 공통 기능이지만 세부 옵션은 구현별로 확인한다.

**관련 명령어**

`pwd`, `pushd`, `popd`, `dirs`, `realpath`.

**공식 참고자료**

https://www.gnu.org/software/bash/manual/


## 명령어의 발견과 실행 환경

Shell이 제공하는 기능과 외부 실행 파일을 구별해야 한다. 도움말은 구현과 설치 버전에 맞는 정보를 확인하는 첫 단계이다. `help`는 Bash 자체의 기능을, `man`과 `info`는 설치된 문서를, `command`와 `which`는 서로 다른 관점에서 실행 대상을 조사한다.

| 명령어 | 역할 |
|---|---|
| `help` | Bash 내장 명령 도움말 |
| `command` | 명령의 실행 및 해석 확인 |
| `alias` | 명령어 별칭 정의 |
| `unalias` | 별칭 제거 |
| `history` | Shell 명령 이력 조회 |
| `fc` | 이력의 명령 확인 및 편집 |
| `man` | 설치된 매뉴얼 조회 |
| `info` | GNU 매뉴얼 탐색 |
| `apropos` | 매뉴얼 설명으로 검색 |
| `whatis` | 매뉴얼의 짧은 설명 조회 |
| `which` | PATH에서 실행 파일 찾기 |
| `whereis` | 실행 파일 및 매뉴얼 위치 조사 |
| `set` | Shell 옵션 및 위치 인수 관리 |
| `env` | 환경을 지정하여 명령 실행 |
| `printenv` | 환경 변수 조회 |
| `export` | Shell 변수를 환경에 포함 |
| `unset` | 변수 또는 함수 정의 제거 |
| `eval` | 문자열을 Shell 코드로 재해석 |

### help — Bash 내장 명령 도움말 {#cmd-help}

Bash 내장 명령과 문법에 대한 짧은 도움말을 표시한다. 외부 명령의 옵션은 해당 도구의 매뉴얼을 확인한다.

**예제**

```bash
help read
```

read의 인수와 옵션이 표시된다. `help -s read`는 사용 형식만 표시한다.

### command — 명령의 실행 및 해석 확인 {#cmd-command}

Shell Function을 우회해 명령을 실행하거나 이름의 해석 결과를 조회한다. `-v`는 해석되는 이름이나 경로를, `-V`는 더 자세한 설명을 표시한다.

**예제**

```bash
command -v printf
```

Bash에서는 일반적으로 printf가 출력된다. 외부 실행 파일 경로만을 보장하는 명령은 아니다.

**동작 원리와 활용**

명령 해석과 실행을 구별한다. `command -v`는 현재 Shell의 해석 결과이며 실행 파일 경로만을 뜻하지 않는다. `command NAME`은 같은 이름의 Shell 함수를 우회한다.

```bash
bash -c 'printf() { echo function; }; command printf "%s\n" external'
```

external이 출력된다. 여기서 printf는 내장 명령이다.

### alias — 명령어 별칭 정의 {#cmd-alias}

대화형 Shell에서 자주 사용하는 명령의 앞부분을 짧은 이름으로 대체한다. 인수를 다루는 복잡한 작업은 Function이 더 적합하다.

**예제**

```bash
alias ll='ls -l'
alias ll
```

정의된 별칭을 표시한다. 비대화형 Bash에서는 기본적으로 Alias 확장이 비활성화된다.

**Alias와 함수의 차이**

Alias는 주로 명령 이름의 치환에 적합하고 인수를 여러 위치에서 활용하는 작업은 함수가 적절하다. 대화형 Bash에서 실행한다.

```bash
alias ll="ls -l"
type ll
unalias ll
```

type은 Alias 정의를 표시한다. 정의가 필요한 Shell에서 실행해야 한다. 스크립트에는 Alias 대신 명령 또는 함수를 직접 쓰는 것이 명료하다.

### unalias — 별칭 제거 {#cmd-unalias}

현재 Shell에서 Alias 정의를 제거한다. 실행 파일 자체를 삭제하지 않는다.

**예제**

```bash
alias demo='printf hello'
unalias demo
```

demo라는 별칭만 제거한다. `unalias -a`는 모든 별칭을 제거하므로 신중히 사용한다.

### history — Shell 명령 이력 조회 {#cmd-history}

대화형 Bash가 관리하는 명령 이력을 표시한다. 이력은 실행의 완전한 감사 기록이 아니다.

**예제**

```bash
history 5
```

최근 이력 다섯 항목까지 표시한다. 비대화형 환경에서는 결과가 없을 수 있으며 비밀 토큰을 명령줄에 직접 넣지 않는다.

### fc — 이력의 명령 확인 및 편집 {#cmd-fc}

Bash에서 이전 명령을 조회하거나 편집한 뒤 다시 실행할 수 있다. 재실행은 부작용을 일으킬 수 있어 먼저 목록을 확인한다.

**예제**

```bash
fc -l -5
```

최근 명령 목록을 표시한다. 이력 항목이 충분한 대화형 Shell을 가정한다.

### man — 설치된 매뉴얼 조회 {#cmd-man}

명령어와 시스템 호출, 설정 파일 등의 매뉴얼을 조회한다. 같은 이름이 여러 Section에 존재할 수 있다.

**예제**

```bash
man 1 printf
```

일반 명령 printf에 관한 문서를 연다. `man 3 printf`는 C 라이브러리 함수 문서이며 설치 여부에 따라 달라진다.

**매뉴얼의 Section 선택**

일반 명령(1), 시스템 호출(2), 라이브러리 함수(3), 설정 파일(5), 관리 명령(8)은 서로 다른 문서 영역이다.

```bash
man -f printf
man 1 printf
# 필요하면 man 3 printf
```

-f는 이름과 짧은 설명을 확인한다. 설치된 문서에 따라 Section 3이 없을 수 있다. 매뉴얼의 SYNOPSIS와 OPTIONS, EXIT STATUS를 함께 확인한다.

### info — GNU 매뉴얼 탐색 {#cmd-info}

GNU 문서를 노드와 링크 구조로 탐색한다. man 페이지보다 긴 개념 해설이 제공되는 경우가 있다.

**예제**

```bash
info coreutils
```

Coreutils 문서를 연다. 설치된 Info 문서가 필요하며 q로 종료한다.

### apropos — 매뉴얼 설명으로 검색 {#cmd-apropos}

매뉴얼 이름과 짧은 설명을 검색한다. 이름을 모를 때 유용하다.

**예제**

```bash
apropos directory
```

directory가 포함된 매뉴얼 항목을 표시한다. 매뉴얼 색인이 필요하다.

### whatis — 매뉴얼의 짧은 설명 조회 {#cmd-whatis}

이름에 대응하는 매뉴얼의 한 줄 설명을 표시한다. `apropos`와 달리 이름 중심 검색이다.

**예제**

```bash
whatis ls
```

ls에 대한 짧은 설명을 표시한다.

### which — PATH에서 실행 파일 찾기 {#cmd-which}

일반적으로 PATH의 실행 파일을 찾는 외부 도구이다. Shell Alias나 Function을 제대로 반영하지 않을 수 있다.

**예제**

```bash
which ls
```

PATH에서 찾은 ls의 경로를 표시한다. 실제 Shell의 해석은 `type` 또는 `command -v`로 확인한다.

**실행 파일과 Shell 해석 비교**

PATH에서 찾은 파일이 실제 Shell이 실행하는 대상과 같다고 가정하지 않는다. Bash의 built-in 및 함수는 별도로 해석된다.

```bash
which printf
type -a printf
command -v printf
```

외부 printf 경로와 Bash built-in이 함께 존재할 수 있다. 스크립트에서 명령 존재 여부를 확인할 때는 command -v가 유용하다.

### whereis — 실행 파일 및 매뉴얼 위치 조사 {#cmd-whereis}

util-linux 구현에서는 표준 위치 등을 조사하여 바이너리, 소스 및 매뉴얼 경로를 표시한다.

**예제**

```bash
whereis ls
```

실행 파일과 매뉴얼 위치가 표시될 수 있다. 현재 Shell이 선택하는 명령과는 별개이다.

### set — Shell 옵션 및 위치 인수 관리 {#cmd-set}

Bash의 실행 옵션을 제어하거나 위치 인수를 설정한다. `set -e`는 모든 오류를 자동 처리하는 기능이 아니다.

**예제**

```bash
set -- 'sample A' 'sample B'
printf '%s\n' "$1" "$2"
```

두 인수의 공백이 보존된다. `set -o`는 현재 옵션 상태를 조회한다.

**동작 원리와 활용**

위치 인수 설정에는 `--`를 사용한다. `set -u`는 미정의 변수 참조를 오류로 처리하며, `set -o pipefail`은 Bash의 Pipeline 종료 상태 규칙을 바꾼다.

```bash
bash -c 'set -- "sample A" B; printf "<%s>\n" "$@"'
```

두 인수가 각각 한 행으로 출력된다.

### env — 환경을 지정하여 명령 실행 {#cmd-env}

외부 명령을 특정 환경 변수 설정으로 실행한다. `-i`는 빈 환경에서 시작하므로 PATH 등 필요한 환경도 명시해야 한다.

**예제**

```bash
env SAMPLE=RNA01 printenv SAMPLE
```

RNA01이 출력된다. 부모 Shell에 SAMPLE을 설정하지 않는다.

**동작 원리와 활용**

환경 변수는 실행하는 자식 프로세스에 전달된다. `-u`는 특정 환경 변수를 제거하고 실행하며, 부모 Shell은 바뀌지 않는다.

```bash
env DEMO=RNA01 sh -c 'printf "%s\n" "$DEMO"'
```

RNA01이 출력된다.

### printenv — 환경 변수 조회 {#cmd-printenv}

자식 프로그램에 전달되는 환경 변수를 출력한다. Shell 내부 변수와 환경 변수는 구별된다.

**예제**

```bash
printenv HOME
```

HOME 값이 표시된다. 전체 환경 출력에는 비밀 정보가 포함될 수 있다.

**특정 환경 변수만 확인**

전체 환경에는 API 키나 접근 토큰이 들어 있을 수 있다. 필요한 변수만 지정한다.

```bash
env OPENWITH_DEMO=RNA01 printenv OPENWITH_DEMO
```

RNA01이 출력된다. env가 설정한 값은 해당 명령의 환경에만 적용된다. 부모 Shell의 변수는 변경되지 않는다.

### export — Shell 변수를 환경에 포함 {#cmd-export}

이후 실행되는 자식 프로그램이 변수 값을 상속하도록 설정한다.

**예제**

```bash
export SAMPLE=RNA01
bash -c 'printf "%s\n" "$SAMPLE"'
```

RNA01이 출력된다. 이미 실행 중인 다른 프로세스의 환경을 변경하지 않는다.

**동작 원리와 활용**

Shell 내부 변수와 자식 프로세스의 환경 변수는 다르다. export는 이후 실행되는 자식에게 값을 전달한다. 이미 실행 중인 프로세스에는 소급 적용되지 않는다.

```bash
bash -c 'DEMO=RNA; export DEMO; sh -c "printenv DEMO"'
```

RNA가 출력된다.

### unset — 변수 또는 함수 정의 제거 {#cmd-unset}

현재 Shell의 변수 또는 Function 정의를 없앤다. `-v`와 `-f`로 대상을 명확히 구별할 수 있다.

**예제**

```bash
sample=RNA01
unset -v sample
printf '%s\n' "${sample-unset}"
```

unset이 출력된다. 읽기 전용 변수는 제거할 수 없다.

**빈 값과 미정의 상태**

변수의 값이 빈 문자열인 것과 변수가 존재하지 않는 것은 다르다. Bash의 ${name-word}와 ${name:-word}는 이 차이를 표현한다.

```bash
demo=
printf "[%s]\n" "${demo-unset}"
unset demo
printf "[%s]\n" "${demo-unset}"
```

첫 출력은 []이고 두 번째는 [unset]이다. 콜론이 없는 표현은 변수가 미정의된 경우에만 기본값을 사용한다.

### eval — 문자열을 Shell 코드로 재해석 {#cmd-eval}

인수를 연결하여 Shell 문법으로 다시 해석한다. 일반적인 변수 확장보다 한 단계 더 해석하므로 외부 입력에는 사용하지 않는다. 배열과 직접 실행이 더 안전한 경우가 많다.

**예제**

```bash
eval 'printf "%s\n" demo'
```

고정된 신뢰 가능한 코드가 실행되어 demo가 출력된다. 사용자 입력을 결합하는 예제는 피한다.

**참고자료**

https://www.gnu.org/software/bash/manual/ — 해당 도구의 구현 및 설치 버전에 맞는 매뉴얼과 함께 확인한다.



## Shell 실행 및 입력·출력

Shell 실행 파일과 내장 명령은 역할이 다르다. 새 Shell에서 실행하면 현재 Shell의 상태와 분리되지만 source는 현재 Shell 안에서 코드를 실행한다. `printf`는 출력 형식을 명확하게 제어하고 `read`는 입력을 변수에 저장한다.

| 명령어 | 역할 |
|---|---|
| `bash` | Bash 실행 및 스크립트 해석 |
| `sh` | POSIX 계열 Shell 실행 |
| `source` | 현재 Shell에서 파일 실행 |
| `exec` | 현재 프로세스를 다른 프로그램으로 대체 |
| `xargs` | 입력 레코드로 명령 인수 구성 |
| `printf` | 형식을 지정한 출력 |
| `echo` | 간단한 문자열 출력 |
| `test` | 조건의 참·거짓 판정 |
| `read` | 입력을 Shell 변수에 저장 |
| `trap` | Signal 및 종료 시 처리 지정 |
| `true` | 성공 상태 반환 |
| `false` | 실패 상태 반환 |

### bash — Bash 실행 및 스크립트 해석 {#cmd-bash}

새 Bash 프로세스를 시작하거나 스크립트를 해석한다. `-c`는 문자열 코드, `-n`은 구문 검사, `-x`는 실행 추적이다.

**예제**

```bash
bash -c 'printf "%s\n" hello'
```

hello가 출력된다. 추적 출력에는 비밀 값이 노출될 수 있다.

**실행 전 구문 검사**

-n은 스크립트의 문법을 검사하며 스크립트의 일반 명령을 실행하지 않는다. 데이터나 파일 경로의 유효성까지 검사하지는 않는다.

```bash
printf '#!/bin/bash\nprintf "hello\\n"\n' > demo.sh
bash -n demo.sh
bash demo.sh
```

문법 오류가 없다면 -n은 성공하고 실제 실행에서 hello가 출력된다. -x 추적은 비밀 값이 포함된 스크립트에 무분별하게 사용하지 않는다.

### sh — POSIX 계열 Shell 실행 {#cmd-sh}

/bin/sh는 배포판이 제공하는 Shell을 가리킨다. Ubuntu에서는 일반적으로 dash이며 Bash 전용 문법을 가정해서는 안 된다.

**예제**

```bash
sh -c 'printf "%s\n" POSIX'
```

POSIX가 출력된다. 배열이나 `[[ ]]` 등 Bash 전용 기능은 사용하지 않는다.

**POSIX 문법과 Bash 확장**

스크립트의 첫 줄에 /bin/sh를 지정하면 Bash 전용 배열이나 [[ ]]를 사용할 수 있다고 가정해서는 안 된다.

```bash
sh -c 'for item in A B; do printf "%s\n" "$item"; done'
```

A와 B가 각각 출력된다. 실행 파일의 실제 구현은 배포판마다 다르며 POSIX 문법을 사용하면 이식성이 높아진다.

### source — 현재 Shell에서 파일 실행 {#cmd-source}

Bash에서 파일의 명령을 현재 Shell에서 실행한다. POSIX에서는 점 명령 `.`을 사용한다. 신뢰하는 파일만 실행한다.

**예제**

```bash
printf 'SAMPLE=RNA01\n' > demo.env
source ./demo.env
printf '%s\n' "$SAMPLE"
```

현재 Shell에 SAMPLE이 설정된다. 단순 데이터 파일을 읽는 명령이 아니다.

### exec — 현재 프로세스를 다른 프로그램으로 대체 {#cmd-exec}

외부 프로그램을 실행하면서 현재 Shell 프로세스를 대체한다. 명령 없이 리다이렉션만 지정하면 현재 Shell의 파일 디스크립터 연결을 변경할 수 있다.

**예제**

```bash
bash -c 'exec printf "%s\n" replaced'
```

자식 Bash가 printf 프로그램으로 대체되고 replaced를 출력한다. 대화형 Shell에서 직접 실행하면 그 Shell이 종료될 수 있다.

### xargs — 입력 레코드로 명령 인수 구성 {#cmd-xargs}

stdin을 읽어 외부 명령의 인수 목록을 구성한다. 기본 공백 분리 방식은 파일명 처리에 위험할 수 있어 NUL 구분을 사용한다.

**예제**

```bash
printf '%s\0' 'sample A' 'sample B' | xargs -0 -r printf '<%s>\n'
```

각 이름이 독립 인수로 전달된다. GNU `-r`은 빈 입력에서 명령 실행을 생략한다. `-P` 병렬 실행은 출력 순서와 자원 사용을 고려한다.

### printf — 형식을 지정한 출력 {#cmd-printf}

고정된 Format String에 값을 전달하여 일관된 출력을 만든다. `echo`와 달리 줄바꿈과 형식을 명시할 수 있다.

**예제**

```bash
printf '%s\t%.2f\n' TP53 12.5
```

TP53과 12.50이 Tab으로 구분되어 출력된다. 외부 문자열을 Format String 자체로 사용하지 않는다.

**동작 원리와 활용**

첫 인수는 출력 형식이다. 사용자 데이터는 형식 문자열에 직접 넣지 않고 `%s`의 인수로 전달한다. `echo`와 달리 줄바꿈을 명시한다.

```bash
printf '%s\t%.2f\n' TP53 12.5
```

TP53과 12.50이 Tab으로 구분된다.

### echo — 간단한 문자열 출력 {#cmd-echo}

짧은 메시지를 출력한다. `-n`, `-e`와 Backslash 해석은 구현 및 Shell 설정별 차이가 있어 이식성이 중요하면 printf를 선택한다.

**예제**

```bash
echo hello
```

hello와 줄바꿈을 출력한다.

**동작 원리와 활용**

간단한 출력에는 편리하지만 `-n`이나 역슬래시 처리 방식은 구현별로 다르다. 데이터가 옵션처럼 보이거나 정확한 형식이 필요하면 printf를 선택한다.

```bash
printf '%s\n' "-n"
```

-n이라는 문자열 자체가 출력된다.

### test — 조건의 참·거짓 판정 {#cmd-test}

조건을 평가하고 종료 상태 0(참) 또는 1(거짓)을 반환한다. 잘못된 표현은 별도의 오류 상태가 될 수 있다.

**예제**

```bash
test -d . && printf '%s\n' directory
```

현재 경로가 디렉터리이면 directory를 출력한다. `[ -d . ]`의 대괄호도 별도 인수이다.

**활용 및 해석**

`test`는 화면에 참·거짓을 출력하는 대신 종료 상태를 반환한다. 따라서 `if` 또는 `&&`와 함께 사용한다. `-f`는 일반 파일, `-r`은 읽기 가능 여부, `-n`은 비어 있지 않은 문자열을 검사한다. 변수는 따옴표로 묶어 인수 경계를 유지한다.

```bash
if test -r /etc/os-release; then
    printf '%s\n' 'readable'
fi
```

`[ -r /etc/os-release ]`도 같은 목적에 사용한다. `[`와 `]`는 각각 별도 인수이므로 공백이 필요하다.

### read — 입력을 Shell 변수에 저장 {#cmd-read}

stdin에서 한 줄을 읽는다. `-r`은 Backslash를 그대로 유지하고 `IFS=`는 앞뒤 구분 문자 제거를 방지한다.

**예제**

```bash
IFS= read -r sample <<< 'sample A'
printf '<%s>\n' "$sample"
```

<sample A>가 출력된다. Here-string은 Bash 기능이다.

**동작 원리와 활용**

기본적으로 IFS에 따라 필드를 나누며 역슬래시를 해석한다. 한 행을 그대로 읽으려면 `IFS= read -r`을 사용한다.

```bash
IFS= read -r line <<< 'A B\C'
printf '%s\n' "$line"
```

공백과 역슬래시가 보존된다. Here-string은 Bash 문법이다.

### trap — Signal 및 종료 시 처리 지정 {#cmd-trap}

Bash가 특정 Signal이나 EXIT 등의 조건을 만났을 때 실행할 동작을 등록한다. SIGKILL과 SIGSTOP은 처리할 수 없다.

**예제**

```bash
bash -c 'trap "echo cleanup" EXIT; echo work'
```

work 다음 cleanup이 출력된다. 실제 정리 작업은 자신이 생성한 임시 자원에만 적용한다.

**임시 자원의 정리**

작업 종료 시 직접 만든 임시 디렉터리만 제거하도록 EXIT 처리기를 등록한다. 아래 코드는 별도의 Bash 스크립트로 실행한다.

```bash
d=$(mktemp -d) || exit 1
trap 'rmdir -- "$d"' EXIT
printf '%s\n' "$d"
```

임시 경로가 출력된 뒤 빈 디렉터리가 제거된다. SIGKILL이나 전원 장애에서는 EXIT 처리기가 실행된다고 보장할 수 없다.

### true — 성공 상태 반환 {#cmd-true}

입력을 처리하지 않고 성공 상태 0을 반환한다. 조건문과 테스트에 유용하다.

**예제**

```bash
true; printf '%s\n' "$?"
```

0을 출력한다.

### false — 실패 상태 반환 {#cmd-false}

입력을 처리하지 않고 상태 1을 반환한다. 오류 처리 분기를 확인할 때 유용하다.

**예제**

```bash
false || printf '%s\n' fallback
```

fallback을 출력한다.

**참고자료**

https://www.gnu.org/software/bash/manual/ — 해당 도구의 구현 및 설치 버전에 맞는 매뉴얼과 함께 확인한다.



# Part II. 파일, 디렉터리 및 저장장치

## 기술 해설 — 파일의 식별과 링크

파일명은 디렉터리 안의 이름이며 inode는 파일의 메타데이터와 데이터 위치 정보를 표현하는 파일시스템 객체이다. 같은 파일시스템에서 두 hard link가 같은 inode를 가리킬 수 있다. 하나의 이름을 제거하더라도 다른 이름이나 열린 파일 참조가 남아 있다면 파일 데이터가 즉시 사라지지 않을 수 있다. Symbolic link는 별도 객체로서 대상 경로를 저장한다. 대상 이름을 변경하면 링크가 끊어질 수 있다.

![Figure II-1. Directory entries, hard links and symbolic links](assets/inodes.png){width=98%}

## 파일 목록과 속성 조회

파일 목록을 보는 것과 파일 객체의 속성을 조사하는 것은 다른 작업이다. `ls`는 목록을 빠르게 살피는 데 적합하며 `stat`은 개별 파일의 메타데이터를 자세하게 보여준다. 파일 내용의 형식을 판별하는 `file`은 후속 개발 대상이다.

| Question | Tool | Example |
|---|---|---|
| 무엇이 있는가? | `ls` | `ls -la` |
| 파일의 속성은 무엇인가? | `stat` | `stat sample.txt` |
| 어떤 형식의 데이터인가? | `file` (planned) | `file sample.txt` |

### ls — 파일 및 디렉터리 목록 확인 {#cmd-ls}

`ls` — list directory contents.

파일과 디렉터리의 목록 및 메타데이터를 표시한다.

디렉터리 인수는 기본적으로 내부 항목을 표시한다. `-d`는 디렉터리 자체를 표시한다. 숨김 파일은 이름이 점으로 시작하는 파일이다. `ls -l`의 첫 필드는 파일 유형과 권한을 나타낸다. 링크 수, 소유자, 그룹, 크기, 시각, 이름이 이어진다. 표시 크기는 파일의 논리적 길이일 수 있으며 디스크에서 소비한 블록 수와 같지 않을 수 있다.

**사용 형식**

`ls [OPTION]... [FILE]...`

**예제**

`ls -1 data`는 항목을 한 줄씩 표시한다. `ls -lh data`는 사람이 읽기 쉬운 크기로 긴 목록을 출력한다.

**주요 옵션 및 Expression**

| Option | Meaning | Caution |
|---|---|---|
| `-l` | 긴 형식 | 시간·권한 표시 방식은 환경 의존 |
| `-a` | 숨김 파일 포함 | `.` 및 `..` 포함 |
| `-A` | 거의 모든 파일 | `.` 및 `..` 제외 |
| `-h` | 읽기 쉬운 크기 | 보통 `-l` 또는 `-s`와 사용 |
| `-t` | 수정 시각 순 | 기본 내림차순 |
| `-d` | 디렉터리 자체 | 내부 목록 아님 |
| `-1` | 이름당 한 줄 | 파일명 자체에 개행이 가능 |
| `-i` | inode 번호 | 다른 파일시스템 간에는 비교 불가 |

**실무 활용**

`ls -lt data`로 최근 수정된 항목을 확인한다. `ls -ld data`로 data 자체의 권한을 확인한다.

**다른 명령어와의 조합**

`ls -li data`로 inode 번호와 링크 수를 조사하고 `stat`으로 해당 파일의 자세한 메타데이터를 확인한다.

**흔히 발생하는 오류**

출력은 터미널, locale, quoting 설정에 따라 달라진다. 공백이나 개행이 포함된 파일명 때문에 `ls` 출력을 자동화 입력으로 파싱하지 않는다. `find -print0` 등 구조적으로 안전한 전달 방식을 이용한다.

**주의사항**

파일명 앞의 `-`는 `--` 또는 `./`로 보호한다.

**구현 및 호환성**

GNU coreutils 기준. `-h`는 전통적인 POSIX 기본 옵션이 아니다.

**관련 명령어**

`find`, `stat`, `du`, `file`, `ln`.

**공식 참고자료**

https://www.gnu.org/software/coreutils/manual/html_node/ls-invocation.html

## 파일 탐색

파일을 찾는 문제는 이름을 아는 경우와 속성 조건을 아는 경우로 나뉜다. `find`는 현재 파일 트리를 직접 탐색하고 조건과 후속 동작을 결합한다. `locate`는 미리 구축된 인덱스를 이용하므로 결과가 최신 상태가 아닐 수 있으며, `fd`는 편리한 이름 검색을 제공하는 별도 도구이다. 후자의 두 도구는 후속 집필 대상이다.

| Tool | Purpose | Trade-off |
|---|---|---|
| `find` | 조건 기반 실시간 트리 탐색 | 탐색 I/O 비용 |
| `locate` | 인덱스 기반 이름 검색 | 인덱스 갱신 시점 의존 |
| `fd` | 간편한 파일명 탐색 | 설치 필요, 기본 제외 규칙 확인 |

### find — 조건에 따른 파일 탐색 {#cmd-find}

`find` — search a directory hierarchy.

지정된 시작 경로에서 파일 트리를 탐색하고 조건에 맞는 항목을 출력하거나 처리한다.

표현식은 Test, Action, Operator로 구성된다. `-type f -name '*.csv'`는 암시적인 AND이다. `-o`는 OR이고 AND가 OR보다 우선한다. 괄호로 명시적으로 그룹화한다. 기본적으로 symbolic link를 따라가지 않는 GNU find의 `-P` 정책이 적용된다. `-L`은 링크를 따라가며 탐색 범위와 결과가 달라질 수 있다.

**사용 형식**

`find [starting-point...] [expression]` (GNU find의 주요 형식).

**예제**

```bash
find data -type f -name '*.tsv'
find data -type f \( -name '*.csv' -o -name '*.tsv' \)
```

따옴표가 없으면 Shell이 먼저 wildcard를 확장할 수 있다. 괄호 앞의 backslash는 Shell이 괄호를 구문으로 해석하지 않게 한다.

**주요 옵션 및 Expression**

| Expression | Meaning |
|---|---|
| `-type f` | 일반 파일 |
| `-type d` | 디렉터리 |
| `-name PATTERN` | basename 패턴 |
| `-iname PATTERN` | 대소문자 무시 (GNU 등) |
| `-size +100M` | GNU find에서 MiB 단위로 올림한 크기가 100보다 큰 파일 |
| `-maxdepth N` | 탐색 깊이 제한 (GNU 등) |
| `-mtime N` | 수정 후 지난 24시간 구간 |
| `-print0` | NUL 구분 경로 출력 |
| `-exec COMMAND {} +` | 여러 경로를 한 호출에 전달 가능 |
| `-exec COMMAND {} \;` | 일치 항목마다 명령 호출 |

**실무 활용**

`find data -type f -size +100M`으로 대형 파일을 조사한다. 탐색 범위를 먼저 제한하면 불필요한 I/O 및 원격 파일시스템 접근을 줄일 수 있다. 파일 수가 많거나 디렉터리의 접근 권한이 다르면 시간이 달라진다.

**다른 명령어와의 조합**

```bash
find data -type f -name '*.tsv' -exec wc -l {} +
find data -type f -name '*.tsv' -print0 |
    xargs -0 -r sha256sum
```

`-exec ... +`는 별도의 텍스트 파싱 없이 여러 경로를 명령 인수로 구성한다. `-print0`/`-0`은 공백뿐 아니라 줄바꿈이 들어 있는 파일명도 보존한다. `wc -l`은 newline 개수를 세므로 CSV 레코드 수나 FASTQ read 수와 항상 같지는 않다.

**흔히 발생하는 오류**

`find data -name '*.csv' -o -name '*.tsv' -type f`는 두 이름 조건 모두에 `-type f`가 적용되는 표현식이 아니다. 명시적으로 그룹화한다. `-exec ... +`와 `\;`의 동작과 오류 처리 방식도 다르다.

**주의사항**

`-delete` 또는 상태를 변경하는 `-exec`를 적용하기 전에 같은 조건을 조회용으로 실행한다. 변경 작업은 검색 결과가 확정된 이후에도 경쟁 조건이 있을 수 있다. 실제 데이터에 대한 삭제 예제는 이번 검증에서 제외한다.

**구현 및 호환성**

GNU findutils 기준. BusyBox 및 POSIX 버전별 지원 옵션을 확인해야 한다.

**관련 명령어**

`locate`, `fd`, `xargs`, `stat`, `grep`, `sha256sum`.

**공식 참고자료**

https://www.gnu.org/software/findutils/manual/



