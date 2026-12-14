# Shell Reference — Quoting과 Pipeline

Quoting은 Shell의 해석 단계에서 인수의 경계를 보존하는 방법이다. 작은따옴표는 내부의 문자들을 그대로 유지하고, 큰따옴표 안에서는 변수 및 명령 치환 등이 여전히 수행될 수 있다. 변수 값에 공백이 들어 있을 가능성이 있으면 `"$var"`로 인용하는 것이 일반적인 안전한 기본값이다. `"$@"`는 각 위치 인수를 독립적인 단어로 보존한다.

Pipeline은 앞 명령의 stdout을 다음 명령의 stdin에 연결한다. stderr는 별도의 스트림으로서 명시적으로 리다이렉션하지 않으면 일반적으로 기존 stderr 연결을 유지한다. 프로그램들은 순차적으로 하나씩 완료되는 것이 아니라 동시에 실행될 수 있다. Pipe가 가득 차면 쓰는 프로세스가 기다릴 수 있다.

![Figure II-2. Shell pipeline and redirection](assets/pipeline.png){width=98%}

```bash
grep ERROR run.log | sort | uniq -c > counts.txt
```

`grep`은 오류가 포함된 줄을 선택하고 `sort`는 동일한 줄이 인접하도록 정렬하며 `uniq -c`는 연속된 동일 줄의 개수를 센다. `>`는 파일을 생성하거나 기존 파일을 잘라낸다. Bash에서 기본 pipeline exit status는 마지막 명령의 상태이며 `set -o pipefail`을 사용하면 앞 명령의 실패도 감지할 수 있다. 다만 grep의 exit status 1은 결과 없음이므로 이를 항상 실행 오류로 해석하지 않는다.

## Shell이 명령을 해석하는 과정

Shell은 입력된 문장을 단순히 공백으로 나누는 프로그램이 아니다. 먼저 인용부호와 연산자를 고려해 구문을 해석하고, 문맥에 따라 확장을 수행한 다음 명령을 실행한다. 다음 그림은 Bash의 일반적인 단순 명령에 대한 개념도이다. 구문 분석과 Alias 확장, 리다이렉션, 대입문 등의 실제 처리에는 별도의 규칙이 있다.

![그림. Shell의 명령 해석 및 실행 과정](assets/shell-expansion.png){width=95%}

| 표현 | 처리 주체 | 결과 |
|---|---|---|
| `$HOME` | Shell | 변수 값 |
| `$(pwd)` | Shell | 명령의 표준 출력(끝의 줄바꿈 제거) |
| `$((2+3))` | Shell | 정수 5 |
| `*.csv` | Shell | 현재 디렉터리에서 일치하는 파일명 |
| `'*.csv'` | 해당 인수를 받은 명령 | 별표를 포함한 문자열 |

Bash의 대표적 확장 순서는 Brace Expansion, Tilde Expansion, Parameter/Arithmetic/Command Substitution, Word Splitting, Filename Expansion, Quote Removal이다. Process Substitution은 지원되는 환경에서 변수 확장 등과 같은 단계에 수행된다. 작은따옴표나 큰따옴표로 보호된 문자열, 대입문 및 `[[ ]]` 내부는 일반적인 인수와 규칙이 다르다.

### 인수 경계와 Quoting

```bash
name='sample A.tsv'
printf '<%s>\n' $name
```

```text
<sample>
<A.tsv>
```

```bash
printf '<%s>\n' "$name"
```

```text
<sample A.tsv>
```

공백이 포함된 파일명을 인수 하나로 전달하려면 큰따옴표가 필요하다. 인용하지 않은 변수 확장은 Word Splitting과 Filename Expansion까지 유발할 수 있다. 단순히 공백만의 문제가 아니라 별표와 물음표가 들어 있는 파일명에도 영향을 준다.

| 형식 | 변수 확장 | 파일명 확장 | 용도 |
|---|---|---|---|
| `$name` | 수행 | 가능 | 의도적으로 분리할 경우에만 |
| `"$name"` | 수행 | 하지 않음 | 하나의 인수 보존 |
| `'$name'` | 하지 않음 | 하지 않음 | 문자 그대로 전달 |
| `\$name` | 하지 않음 | 문맥에 따름 | 달러 기호 보호 |

### 환경 변수와 Shell 변수

```bash
sample=RNA01
bash -c 'printf "%s\n" "${sample-unset}"'
export sample
bash -c 'printf "%s\n" "$sample"'
```

```text
unset
RNA01
```

Shell의 변수는 자동으로 자식 프로세스에 전달되지 않는다. `export`로 환경에 포함시키면 이후 실행되는 프로그램이 값을 상속한다. 자식 프로세스가 자신의 환경을 변경해도 부모 Shell의 환경은 바뀌지 않는다. `LC_ALL=C sort data.txt`와 같이 명령 앞에 환경 변수를 지정하면 외부 명령의 실행 환경에만 적용할 수 있다.

### 표준 스트림과 리다이렉션

| 표기 | 의미 |
|---|---|
| `> file` | stdout을 파일로 연결, 기존 내용 잘라냄 |
| `>> file` | stdout을 파일 끝에 추가 |
| `2> file` | stderr를 파일로 연결 |
| `< file` | stdin을 파일에서 읽음 |
| `2>&1` | 현재 stdout의 연결을 stderr에 복제 |
| `|` | 앞 명령의 stdout을 다음 명령의 stdin에 연결 |

리다이렉션은 왼쪽에서 오른쪽으로 적용된다. `program > all.log 2>&1`은 두 스트림을 파일에 연결하지만, `program 2>&1 > out.log`는 stderr를 기존 stdout에 연결한 후 stdout만 파일로 바꾼다. 따라서 두 명령은 동일하지 않다.

```bash
bash -c 'echo result; echo diagnostic >&2' > out.log 2> err.log
cat out.log err.log
```

```text
result
diagnostic
```

**주의사항**

`sort data.txt > data.txt`처럼 입력과 출력 경로를 같게 지정하면 Shell이 명령 실행 전에 파일을 비워 버릴 수 있다. 별도 출력 파일에 기록하고 결과를 검증한 후 교체한다. 임시 파일과 원본의 권한 및 파일시스템 차이도 고려해야 한다.

### Pipeline과 종료 상태

```bash
false | true
printf '%s\n' "$?"
set -o pipefail
false | true
printf '%s\n' "$?"
```

```text
0
1
```

Bash의 기본 Pipeline 종료 상태는 마지막 명령의 상태이다. `pipefail`을 사용하면 실패한 명령 중 가장 오른쪽 명령의 상태가 전체 결과가 된다. `PIPESTATUS` 배열은 각 구성 명령의 상태를 제공하지만 다음 명령을 실행하면 값이 변경될 수 있으므로 즉시 저장해야 한다. `grep`의 결과 없음(1)이나 `head`가 일찍 종료하여 발생하는 SIGPIPE 등은 별도로 해석해야 한다.

공식 참고자료: https://www.gnu.org/software/bash/manual/html_node/Shell-Expansions.html 및 https://www.gnu.org/software/bash/manual/html_node/Redirections.html

## 조건과 종료 상태: Shell은 무엇을 판단하는가?

Shell의 조건문은 Python처럼 임의의 값을 Boolean으로 변환하는 방식이 아니라 명령의 종료 상태를 기준으로 분기한다. 상태 0은 성공을 뜻하며, 0 이외의 값은 명령마다 의미가 다르다. `test`, `[ ]`, `[[ ]]`는 조건을 조사하는 방법이다.

| 표현 | 주요 역할 | 유의점 |
|---|---|---|
| `test -f file` | 일반 파일 확인 | 인수 경계를 Quoting으로 보존한다. |
| `[ "$n" -gt 0 ]` | 정수 비교 | 대괄호 앞뒤의 공백이 필요하다. |
| `[[ $name == *.tsv ]]` | Bash 패턴 비교 | 오른쪽 패턴을 인용하면 의미가 바뀐다. |
| `[[ $name =~ $regex ]]` | Bash ERE 검사 | Regex와 Globbing을 혼동하지 않는다. |
| `(( n > 0 ))` | Bash 정수 산술 평가 | 산술값이 0이면 종료 상태는 1이다. |

```bash
name='sample 01.tsv'
if [[ $name == *.tsv ]]; then
    printf 'TSV: %s\n' "$name"
else
    printf '다른 형식\n'
fi
```

결과는 `TSV: sample 01.tsv`이다. 파일명의 확장자를 검사할 뿐 실제 TSV 데이터의 구조까지 검증하지는 않는다.

`&&`와 `||`는 조건에 따라 다음 명령을 실행하지만, `A && B || C`에서 C는 A가 실패한 경우뿐 아니라 B가 실패한 경우에도 실행된다. 복잡한 분기는 `if`를 사용하면 의미가 더 분명하다.

## 반복문과 배열: 인수 경계를 유지하는 방법

```bash
samples=('RNA 01.tsv' 'RNA 02.tsv')
for sample in "${samples[@]}"; do
    printf '<%s>\n' "$sample"
done
```

```text
<RNA 01.tsv>
<RNA 02.tsv>
```

`"${samples[@]}"`는 배열의 각 요소를 별도 인수로 보존한다. 배열을 하나의 문자열로 합쳤다가 다시 나누는 방식은 공백, 탭, 줄바꿈이 포함된 파일명에서 문제가 된다. Bash 배열은 POSIX sh의 공통 기능이 아니다.

`while`은 조건 명령이 성공하는 동안 반복하고 `until`은 조건 명령이 성공할 때까지 반복한다. 텍스트의 각 행을 처리할 때 다음 방식은 Backslash와 마지막 줄바꿈이 없는 행을 보존한다.

```bash
printf 'sample A\nsample B' > samples.txt
while IFS= read -r line || [[ -n $line ]]; do
    printf '[%s]\n' "$line"
done < samples.txt
```

Pipeline 뒤의 `while`에서 수정한 변수가 부모 Shell에 남는다고 가정하지 않는다. Bash는 일반적으로 Pipeline의 각 구성 요소를 별도의 Subshell에서 실행하며 일부 옵션과 실행 환경에 예외가 있다.

## 함수와 위치 인수

함수는 반복되는 명령들을 묶어 이름을 부여한다. 함수 안에서 `$1`, `$2` 등은 해당 함수에 전달한 인수를 의미하고, `"$@"`는 전체 인수를 경계까지 보존한다. `local`은 Bash 함수 내부의 변수를 선언한다.

```bash
report_sample() {
    local sample=$1
    printf 'sample=%s\n' "$sample"
}
report_sample 'RNA 01'
```

결과는 `sample=RNA 01`이다. `return`은 함수의 종료 상태를 지정하며 문자열이나 부동소수점 값 자체를 반환하지 않는다. 데이터 반환에는 stdout을 사용할 수 있고 진단 메시지는 stderr로 분리한다.

## Parameter Expansion과 명령 치환

| 표현 | 의미 |
|---|---|
| `${name:-unknown}` | 변수가 없거나 빈 경우 기본값 사용 |
| `${name-unknown}` | 변수가 없는 경우에만 기본값 사용 |
| `${name:?missing}` | 없거나 빈 경우 오류 진단 |
| `${path##*/}` | 가장 긴 일치 접두사를 제거하여 마지막 경로 구성요소 추출 |
| `${name%.tsv}` | 일치하는 접미사 제거 |
| `${#name}` | 문자열 길이 |

```bash
path='data/RNA 01.tsv'
name=${path##*/}
printf '%s\n' "${name%.tsv}"
```

`RNA 01`이 출력된다. 경로 문자열의 처리일 뿐 파일시스템을 조사하지 않는다. `$(command)`는 표준 출력의 끝에 있는 줄바꿈을 제거하므로 임의의 바이너리 데이터나 NUL 구분 파일 목록을 저장하는 용도로 적절하지 않다.

## Here-document와 Process Substitution

Here-document는 여러 행을 명령의 stdin으로 전달한다. 구분자에 따옴표를 사용하면 본문에서 변수 확장과 명령 치환을 방지한다.

```bash
cat <<'END'
SAMPLE=$sample
END
```

출력은 문자 그대로 `SAMPLE=$sample`이다. Process Substitution은 Bash에서 명령의 출력이나 입력을 파일명처럼 전달할 수 있는 기능이다.

```bash
comm -12 <(printf '%s\n' A C | sort) <(printf '%s\n' B C | sort)
```

두 정렬 입력에 공통인 `C`가 출력된다. Process Substitution 내부의 실패가 외부 명령의 종료 상태에 자동 반영되는 것은 아니므로 중요한 분석에서는 별도 파일과 명시적인 상태 검사를 고려한다.

## 오류 처리와 재현 가능한 실행

`set -e`, `set -u`, `set -o pipefail`은 서로 다른 기능이다. `-e`는 조건문, AND/OR 목록 등 여러 문맥에서 예외가 있으며 모든 실패를 포착하지 않는다. `-u`는 설정되지 않은 변수의 사용을 제한하지만 값이 비어 있는 상황을 검증하지는 않는다. 오류를 명시적으로 검사하는 습관이 중요하다.

```bash
if grep -q '^ERROR ' run.log; then
    printf '오류 레코드 발견\n'
else
    status=$?
    if [[ $status -eq 1 ]]; then
        printf '오류 레코드 없음\n'
    else
        printf '로그 검사 실패: %s\n' "$status" >&2
    fi
fi
```

이 예제는 run.log가 준비된 상태에서 실행한다. 결과 없음과 파일 읽기 오류를 구분한다. 장시간 실험에서는 실행 명령, 입력 데이터의 식별자, 도구 버전 및 종료 상태도 기록한다.

## 스크립트 실행 환경과 이식성

로그인 Shell, 대화형 Shell, 비대화형 Shell의 시작 파일은 서로 다르다. `.bashrc`를 수정하더라도 모든 예약 작업이나 원격 실행에서 동일한 환경을 상속받는 것은 아니다. 스크립트의 첫 줄과 실제 실행 방법을 일치시키고 필요한 PATH와 작업 디렉터리를 명시한다. `bash -n script.sh`는 구문 검사를 수행하지만 실행 결과의 정확성을 검증하지 않는다. `bash -x script.sh`는 실행 추적을 제공하므로 비밀 정보가 포함될 수 있는 스크립트에는 주의한다.

공식 참고자료: https://www.gnu.org/software/bash/manual/ — 조건문, 배열, 함수, 확장, Shell 옵션 및 시작 파일의 상세 규칙을 확인한다.


## 구현별 공식 자료 안내

- Bash 내장 명령과 확장: https://www.gnu.org/software/bash/manual/
- GNU Coreutils: https://www.gnu.org/software/coreutils/manual/
- jq의 Filter, 출력 형식과 종료 상태: https://jqlang.org/manual/
- GNU findutils와 xargs: https://www.gnu.org/software/findutils/manual/
- 시스템 명령 및 설치 버전에 맞는 매뉴얼: https://man7.org/linux/man-pages/ 및 https://manpages.ubuntu.com/
- yq의 구현은 설치된 실행 파일의 버전과 공식 프로젝트 문서를 확인한다.

## 여러 입력 옵션을 처리하는 스크립트

프로그램의 동작을 바꾸는 옵션과 입력 파일을 구분하면 같은 스크립트를 여러 연구 조건에서 재사용할 수 있다. `case`는 값의 패턴에 따라 분기하며, `getopts`는 짧은 옵션과 그 인수를 해석한다. Bash의 `case` 패턴은 Regex가 아니라 Shell 패턴이다.

```bash
kind='expression.tsv'
case "$kind" in
    *.tsv) printf 'Tab-separated data\n' ;;
    *.csv) printf 'Comma-separated data\n' ;;
    *) printf 'Unknown format\n' ;;
esac
```

다음 코드를 `report.sh`로 저장한다. `-n`에 출력 행 수를 전달하고 `-h`로 사용 형식을 확인한다. `OPTIND`는 다음 처리 대상의 위치를 나타낸다. 스크립트는 데이터를 변경하지 않는다.

```bash
#!/usr/bin/env bash
n=5
while getopts ':n:h' opt; do
    case "$opt" in
        n) n=$OPTARG ;;
        h) printf 'Usage: %s [-n N] FILE\n' "$0"; exit 0 ;;
        :) printf 'Missing argument: -%s\n' "$OPTARG" >&2; exit 2 ;;
        \?) printf 'Unknown option: -%s\n' "$OPTARG" >&2; exit 2 ;;
    esac
done
shift "$((OPTIND - 1))"
if [[ $# != 1 || ! $n =~ ^[0-9]+$ ]]; then
    printf 'Expected one file and a nonnegative integer\n' >&2
    exit 2
fi
head -n "$n" -- "$1"
```

```bash
printf 'A\nB\nC\n' > samples.txt
bash report.sh -n 2 samples.txt
```

예상 결과는 A와 B의 두 행이다. 옵션 인수의 형식을 검사하지 않으면 사용자의 입력이 하위 명령에서 뜻밖의 옵션이나 잘못된 값으로 처리될 수 있다. `getopts`는 긴 옵션(`--name`)을 일반적으로 직접 처리하지 않는다.

## 연관 배열과 집계

Bash의 일반 배열은 정수 인덱스를 사용하지만 연관 배열은 문자열을 키로 사용한다. 예를 들어 샘플 ID에 대응하는 실험 그룹을 저장할 수 있다. 데이터가 크거나 수치 계산이 복잡하면 awk 또는 Python의 자료구조가 더 적합하다.

```bash
declare -A group=([RNA01]=control [RNA02]=treated)
printf '%s\n' "${group[RNA02]}"
```

`treated`가 출력된다. 연관 배열의 열거 순서를 입력 순서라고 가정하면 안 된다. POSIX sh에서는 Bash의 연관 배열 문법을 사용하지 않는다.

## 스크립트의 진단과 디버깅

| 도구 | 확인 대상 |
|---|---|
| `bash -n script.sh` | 실행 전 구문 오류 |
| `bash -x script.sh` | 확장된 명령과 실행 흐름 |
| `shellcheck script.sh` | 정적 분석을 통한 잠재적 문제 |
| 실행 테스트 | 실제 출력과 종료 상태 |

`bash -n`은 명령을 실행하지 않는다. 따라서 파일 존재 여부, 권한 및 계산의 올바름까지 검증할 수 없다. `bash -x`는 실제 실행을 수반하며 변수 값이 로그에 노출될 수 있다. 토큰이나 비밀번호를 처리하는 코드에서는 추적을 끄고 로그 접근을 제한한다.

```bash
printf 'if true; then echo OK; fi\n' > demo.sh
bash -n demo.sh
bash -x demo.sh
```

## 시작 파일과 실행 문맥

대화형 Shell과 스크립트의 초기화 방식은 동일하지 않다. Bash의 대화형 로그인 Shell은 `/etc/profile`과 사용자 로그인 설정 파일 중 적용되는 파일을 읽으며, 대화형 비로그인 Shell은 일반적으로 `~/.bashrc`를 읽는다. 비대화형 Bash는 조건에 따라 `BASH_ENV`를 사용한다. 배포판 설정이나 호출 방법에 따라 차이가 있다.

```bash
printf 'flags=%s\n' "$-"
shopt -q login_shell && echo login || echo non-login
```

대화형 Shell에서 성공한 명령이 cron이나 Slurm에서도 동일하게 실행된다고 가정하지 않는다. 작업 디렉터리, PATH, 환경 변수, 명령 버전을 명시하고 필요한 입력 및 출력 경로를 기록한다.

## 파일 이름과 안전한 자동화

공백을 포함하는 파일명은 Linux에서 정상적인 이름이다. 명령 결과를 `for f in $(find ...)`에 넘기면 단어 분리와 파일명 확장이 일어나 경계가 깨질 수 있다. 파일명은 따옴표로 보호하고, 여러 이름을 전달할 때는 NUL 구분자 또는 배열을 사용한다.

```bash
mkdir -p demo
printf 'A\n' > 'demo/sample A.tsv'
printf 'B\n' > 'demo/sample B.tsv'
find demo -type f -name '*.tsv' -print0 |
    while IFS= read -r -d '' path; do
        wc -l -- "$path"
    done
```

이 반복문은 각 파일에 대해 행 수를 출력한다. Pipeline 뒤의 반복문은 Bash에서 일반적으로 Subshell에서 실행되므로 그 안에서 변경한 변수가 부모 Shell에 남는다고 가정하지 않는다.

## 파일 디스크립터와 리다이렉션의 순서

파일 디스크립터는 프로세스가 열린 파일, Pipe, Socket 등의 입출력 대상을 참조하는 정수 번호이다. 일반적으로 0은 표준 입력, 1은 표준 출력, 2는 표준 오류이다. `2>&1`은 그 시점에 1번이 가리키는 대상을 2번에도 연결한다. 두 표현의 순서가 결과를 결정한다.

| 표현 | 표준 출력 | 표준 오류 |
|---|---|---|
| `> out.log 2>&1` | out.log | out.log |
| `2>&1 > out.log` | out.log | 원래 표준 출력 |
| `> out.log 2> err.log` | out.log | err.log |

```bash
( printf 'OUT\n'; printf 'ERR\n' >&2 ) > combined.log 2>&1
cat combined.log
```

```text
OUT
ERR
```

오류 출력만 별도로 저장하려면 `2> err.log`를 사용한다. `>`는 기존 파일을 잘라내므로 중요한 로그를 보존해야 한다면 새 이름을 사용하거나 의도적으로 `>>`를 선택한다. 같은 입력 파일을 읽으면서 그 파일로 직접 리다이렉션하면 명령 실행 전에 내용이 사라질 수 있다.

## 배열과 위치 인수의 경계

`"$@"`는 각 위치 인수를 독립적으로 전달한다. `"$*"`는 모든 인수를 하나의 문자열로 결합한다. 배열의 `"${array[@]}"`도 각각의 요소 경계를 보존한다.

```bash
set -- 'sample A' 'sample B'
printf '<%s>\n' "$@"
printf '<%s>\n' "$*"
```

```text
<sample A>
<sample B>
<sample A sample B>
```

파일 경로를 다른 프로그램에 전달하는 함수에서는 `"$@"`를 사용하는 것이 일반적이다. 인수가 하나도 없는 경우에도 `"$@"`는 불필요한 빈 인수를 만들지 않는다.

## 종료 상태의 구분과 Pipeline 진단

명령의 종료 상태 0은 관례적으로 성공을 의미한다. 0 이외의 의미는 각 도구의 계약에 따라 다르다. grep은 일치 없음에 1, 오류에 2를 반환하는 것이 일반적이다. Bash에서는 PIPESTATUS 배열을 통해 직전 Pipeline의 각 명령의 상태를 확인할 수 있다.

```bash
false | true
printf '%s\n' "${PIPESTATUS[@]}"
```

```text
1
0
```

PIPESTATUS는 다음 명령 실행으로 갱신되므로 즉시 읽어야 한다. `set -o pipefail`을 사용해도 어떤 명령이 실패했는지 자동으로 알려 주는 것은 아니다. `set -e` 역시 조건문, 논리 연산 등 문맥별 예외가 있으므로 명시적인 오류 처리와 함께 사용한다.
