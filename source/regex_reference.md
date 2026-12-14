# 정규표현식 Reference — 공통 패턴 기술

정규표현식은 문자열의 구조를 표현하는 언어이다. `grep`은 일치하는 행을 검색하고 `sed`는 텍스트 변환에 활용하며 `awk`는 레코드 선택과 필드 처리에 이용한다. Shell Globbing과 정규표현식은 서로 다른 문법이다.

| 표현 | Shell Globbing | 정규표현식(ERE) |
|---|---|---|
| `*` | 임의 길이 문자열 | 앞 요소 0회 이상 반복 |
| `?` | 임의 문자 하나 | 앞 요소 0회 또는 1회 |
| `.` | 마침표 | 임의 문자 하나(행 단위 검색 기준) |
| `[abc]` | 문자 중 하나 | 문자 중 하나 |
| `^`, `$` | 패턴에서 일반 문자(문맥 주의) | 시작과 끝 위치 |

`ls *.csv`에서는 Shell이 파일명을 확장한다. `grep -E '.*\.csv$' files.txt`에서는 Shell이 인용된 패턴을 전달하고 grep이 행에 대해 패턴을 평가한다.

## 기본 패턴과 반복

| 표현 | 의미 | 예시 |
|---|---|---|
| `[0-9]` | ASCII 숫자 범위(C locale) | `7` |
| `[[:digit:]]` | 숫자 문자 클래스 | `3` |
| `[^,]` | 쉼표 이외 문자 | `A` |
| `+` | 1회 이상 반복 | `[0-9]+` |
| `{3}` | 정확히 3회 | `[0-9]{3}` |
| `(A|B)` | A 또는 B | `A` |
| `^`, `$` | 행 시작과 끝 | `^ERROR$` |

```bash
printf '%s\n' SAMPLE_001 SAMPLE_23 SAMPLE_1234 sample_023 > ids.txt
LC_ALL=C grep -E '^SAMPLE_[0-9]{3}$' ids.txt
```

결과는 `SAMPLE_001`이다. 시작과 끝 위치를 함께 지정하므로 숫자가 세 개가 아닌 경우는 제외한다. 작은따옴표는 Shell의 해석을 방지한다.

## BRE, ERE, PCRE 비교

| 기능 | BRE | ERE | PCRE |
|---|---|---|---|
| 그룹 | `\(...\)` | `(...)` | `(...)` |
| 1회 이상 반복 | `\+` (GNU 확장) | `+` | `+` |
| 반복 횟수 | `\{2,4\}` | `{2,4}` | `{2,4}` |
| 선택 | `\|` (GNU 확장) | `\|` 대신 수직선 | 수직선 |
| Lookahead | 미지원 | 미지원 | 지원 |
| Lazy quantifier | 미지원 | 미지원 | 지원 |

GNU grep의 기본은 BRE, `-E`는 ERE, `-P`는 지원되는 빌드에서 PCRE를 선택한다. `sed`는 기본 BRE, `-E`는 ERE이며 `awk`는 ERE를 기반으로 한다. `rg`의 기본 엔진은 PCRE가 아니며 `-P`의 지원 여부는 빌드에 의존한다. Python `re`도 별도의 문법과 동작을 가지므로 결과가 항상 같다고 가정하지 않는다.

```bash
printf '%s\n' A12 B C3 > records.txt
grep '[0-9]\+' records.txt
grep -E '[0-9]+' records.txt
```

두 명령은 이 ASCII 데이터에서 A12와 C3을 선택한다. `grep -F`는 패턴을 정규표현식이 아닌 고정 문자열로 검색한다.

## 검색, 추출, 치환 비교

| 도구 | 역할 | 표현 |
|---|---|---|
| `grep -E` | 행 검색 | 패턴 |
| `grep -oE` | 일치 부분 추출 | 패턴 |
| `sed -E` | 치환 | `s/pattern/replacement/` |
| `awk` | 조건 판정과 필드 처리 | `/pattern/` |
| `find -regex` | 전체 경로 검사 | 구현별 정규표현식 |
| Bash `[[ =~ ]]` | 조건 검사 | ERE |

```bash
grep -oE '[0-9]+' records.txt
sed -E 's/[0-9]+/NUM/g' records.txt
awk '/[0-9]+/ {print $0}' records.txt
```

첫 번째는 12와 3을 추출한다. 두 번째는 ANUM, B, CNUM을 출력한다. 세 번째는 A12와 C3을 출력한다. `sed`는 기본적으로 원본 파일을 수정하지 않는다. `-i`는 직접 수정이므로 별도 백업 및 검토가 필요하다.

이 장은 기본 패턴을 먼저 설명하고 이후 절에서 그룹 캡처, Backreference, 탐욕적 반복, Lookaround, Unicode, 성능 및 과학 데이터 응용으로 확장한다. 공식 참고자료: https://www.gnu.org/software/grep/manual/ 및 https://www.gnu.org/software/sed/manual/.

## 그룹, 캡처 및 치환

괄호는 복수의 요소를 하나의 단위로 묶는다. ERE에서 `(AB|CD)+`는 AB 또는 CD가 한 번 이상 연속되는 패턴을 뜻한다. 그룹을 캡처하는 엔진에서는 일치한 부분을 나중에 참조할 수 있다. 그룹 자체의 반복과 개별 문자의 반복은 의미가 다르다.

```bash
printf '%s\n' ABAB CDAB AABB | grep -E '^(AB|CD)+$'
```

```text
ABAB
CDAB
```

샘플 ID의 접두사와 숫자를 분리하고 형식을 변경한다.

```bash
printf '%s\n' SAMPLE_023 CONTROL_018 | sed -E 's/^([A-Z]+)_([0-9]+)$/\2-\1/'
```

```text
023-SAMPLE
018-CONTROL
```

`\1`과 `\2`는 sed의 대체 문자열에서 각각 첫 번째와 두 번째 캡처 그룹의 값을 의미한다. 정규표현식 내부에서 이전 그룹에 일치한 문자열을 다시 요구하는 Backreference와 대체 문자열에서 사용하는 참조는 구분한다. ERE의 패턴 내부 Backreference는 모든 구현에서 이식 가능한 기능이 아니다.

## 반복의 탐욕성과 일치 범위

```bash
printf '%s\n' '<a>first</a><a>second</a>' | grep -oE '<a>.*</a>'
```

```text
<a>first</a><a>second</a>
```

POSIX 정규표현식은 기본적으로 가장 왼쪽에서 시작하는 가장 긴 일치를 선택한다. PCRE 계열에서는 반복 연산자의 탐욕성 및 선택 순서에 따라 결과가 달라질 수 있다. 다음 명령은 PCRE 지원 GNU grep에서만 사용할 수 있다.

```bash
printf '%s\n' '<a>first</a><a>second</a>' | grep -oP '<a>.*?</a>'
```

```text
<a>first</a>
<a>second</a>
```

`*?`는 PCRE의 Lazy quantifier이다. 이 예제는 탐욕성의 차이를 설명하기 위한 작은 문자열이며 실제 HTML 또는 XML의 구조적 분석에는 전용 파서를 사용한다.

## Lookaround와 경계 조건

Lookahead와 Lookbehind는 주변 문자의 조건을 검사하되 조건 검사 부분을 결과에 포함하지 않는 표현이다. PCRE 지원 여부와 Lookbehind의 길이 제약은 엔진 및 버전에 따라 달라진다.

```bash
printf '%s\n' 'ID=023;VALUE=18' | grep -oP '(?<=ID=)[0-9]+'
```

```text
023
```

ERE만 사용 가능한 환경에서는 `sed`의 그룹 캡처와 치환으로 같은 목적을 달성할 수 있다.

```bash
printf '%s\n' 'ID=023;VALUE=18' | sed -nE 's/^ID=([0-9]+);.*/\1/p'
```

두 방법의 일치 범위는 일반적으로 동일하지 않다. 두 번째 표현은 행 시작부터 ID가 있어야 하며 첫 번째는 행 중간의 ID도 찾는다. 이처럼 문법을 바꿀 때는 의도와 입력 조건을 다시 검증한다.

## 식별자 검증과 과학 데이터

![그림. 샘플 식별자 패턴의 구성](assets/regex-id.png){width=95%}

```bash
printf '%s\n' SAMPLE_001 SAMPLE_023 SAMPLE_23 SAMPLE_1234 sample_023 > samples.txt
LC_ALL=C grep -nEv '^SAMPLE_[0-9]{3}$' samples.txt
```

```text
3:SAMPLE_23
4:SAMPLE_1234
5:sample_023
```

`-v`를 사용하면 규칙을 위반하는 행을 찾을 수 있다. 다만 모든 식별자가 정규표현식에 일치하더라도 중복 여부, 실제 샘플 존재 여부, 실험 계획과의 일관성은 검증되지 않는다. 형식 검증과 데이터의 의미 검증을 구분한다.

## Locale, Unicode 및 성능

`[0-9]`의 의도를 ASCII 숫자로 제한하려면 `LC_ALL=C`를 사용할 수 있다. 그러나 Unicode 데이터를 처리할 때는 문자 클래스와 대소문자 처리 규칙이 달라질 수 있으며 C Locale은 모든 언어의 문자를 자연스럽게 처리하는 환경이 아니다. Python `re`의 `\d`는 기본 Unicode 문자열에서 ASCII 이외의 십진 숫자도 포함할 수 있다. GNU grep의 PCRE 모드와 동일하다고 가정하지 않는다.

정규표현식이 불필요한 고정 문자열 검색에서는 `grep -F`가 더 직접적인 표현이다. 복잡한 반복과 Backreference가 포함된 패턴은 실행 시간이 크게 증가할 수 있다. 외부에서 받은 패턴을 제한 없이 서비스에서 실행하지 않으며, 테스트 데이터 크기와 실행 시간 제한을 설정한다.

## Python과 Shell의 연결

```python
import re
pattern = re.compile(r"SAMPLE_[0-9]{3}")
for sample in ["SAMPLE_023", "SAMPLE_23"]:
    print(sample, bool(pattern.fullmatch(sample)))
```

```text
SAMPLE_023 True
SAMPLE_23 False
```

Python의 Raw String은 Python 문자열 리터럴의 Backslash 처리와 Regex의 Backslash 처리를 구별하는 데 유용하다. `fullmatch`는 전체 문자열을 검사한다. Python의 Regex와 GNU grep의 행 단위 검색은 데이터 처리 단위부터 다를 수 있다. Python Reference의 관련 설명과 연결하고, 상세 Python API 설명을 중복 작성하지 않는다.

공식 참고자료: https://docs.python.org/3/library/re.html 및 https://www.gnu.org/software/grep/manual/html_node/Regular-Expressions.html

## 정규표현식 빠른 참조와 선택 기준

| 목적 | 표현(ERE 기준) | 예제 |
|---|---|---|
| 고정 문자열 검색 | 정규표현식 불필요 | `grep -F 'a.b' data.txt` |
| 행 전체 일치 | `^...$` 또는 grep -x | `grep -xE '[ACGT]+' seq.txt` |
| 빈 행 확인 | `^$` | `grep -n '^$' data.txt` |
| 공백만 포함된 행 | `^[[:space:]]*$` | `grep -nE '^[[:space:]]*$' data.txt` |
| 선택 | `(A|B)` | `grep -E '^(A|B)[0-9]+$' ids.txt` |
| 정확한 반복 | `{n}` | `grep -E '^S[0-9]{3}$' ids.txt` |

고정 문자열 검색에 불필요한 Regex를 사용하면 마침표, 대괄호 등의 해석 때문에 잘못된 결과를 얻을 수 있다. `grep -F`와 `grep -E`의 차이를 먼저 확인한다.

```bash
printf '%s\n' 'a.b' 'axb' | grep -F 'a.b'
printf '%s\n' 'a.b' 'axb' | grep -E 'a.b'
```

첫 번째 명령은 a.b만 출력하고 두 번째 명령은 두 행 모두 출력한다. 마침표가 Regex에서 임의의 한 문자와 일치하기 때문이다.

## Bash와 GNU find의 패턴 처리 비교

```bash
sample=SAMPLE_023
regex='^SAMPLE_([0-9]{3})$'
if [[ $sample =~ $regex ]]; then
    printf '%s\n' "${BASH_REMATCH[1]}"
fi
```

023을 출력한다. `BASH_REMATCH[0]`은 전체 일치 부분이며 뒤의 요소는 캡처 그룹이다. 오른쪽의 변수 확장 전체를 인용하면 Bash에서는 문자 그대로의 비교가 될 수 있으므로 Regex 변수의 사용법을 구별한다.

```bash
find . -regextype posix-extended -type f -regex '.*[.]tsv'
```

GNU find의 `-regex`는 파일명만이 아니라 탐색 중 사용하는 전체 경로에 적용된다. `-regextype`은 이후 표현식에 영향을 주므로 순서를 지킨다. 일반 확장자 검색에는 `-name '*.tsv'`가 더 간편하다.

## 형식 검증과 의미 검증을 구별하는 실습

```bash
printf '%s\n' SAMPLE_001 SAMPLE_001 SAMPLE_003 sample_004 > ids.txt
LC_ALL=C grep -nEv '^SAMPLE_[0-9]{3}$' ids.txt
LC_ALL=C sort ids.txt | uniq -d
```

```text
4:sample_004
SAMPLE_001
```

첫 번째 검색은 형식 위반을 조사하고 두 번째 Pipeline은 중복을 조사한다. 식별자 목록의 실제 실험 계획과의 대응 관계는 별도의 검증 대상이다. FASTA, FASTQ, CSV 등 구조가 있는 파일의 완전성은 단순 행 단위 Regex만으로 검증하지 않는다.

## 성능과 검증 방법

작은 입력으로 정상 일치, 불일치, 빈 입력, 경계 조건, 특수문자 및 Unicode 사례를 확인한 다음 실제 데이터로 확대한다. Regex의 실행 시간은 엔진, 패턴, 입력에 따라 달라지며 단일 예제의 속도로 일반화하지 않는다. GNU grep의 `-P`와 Python의 re, ripgrep의 기본 엔진은 같은 구현이 아니다. 사용한 도구 버전 및 Locale을 기록한다.

## 문자 집합, 반복, 위치 조건의 조합

정규표현식에서 문자 집합은 한 문자의 후보를 표현한다. 반복은 바로 앞 요소 또는 그룹에 적용된다. `^`와 `$`는 문자가 아니라 위치 조건이다. `grep -E`에서 다음 패턴은 `RNA` 또는 `DNA`에 이어 두 자리 숫자가 나오는 행 전체와 일치한다.

```bash
printf '%s\n' RNA01 DNA12 RNA1 RNA123 xRNA01 | grep -E '^(RNA|DNA)[0-9]{2}$'
```

예상 출력은 RNA01과 DNA12이다. 괄호가 없으면 선택 연산자의 적용 범위가 달라진다. 따라서 그룹으로 의도를 명시한다.

| 목적 | 표현 | 설명 |
|---|---|---|
| 문자 그대로 검색 | `grep -F 'a.b'` | 마침표를 일반 문자로 해석한다. |
| 행 전체 검증 | `grep -xE '[0-9]+'` | 숫자로 이루어진 행만 선택한다. |
| 패턴의 일부 추출 | `grep -oE '[0-9]+'` | 일치한 문자열만 출력한다. |
| 패턴이 없는 행 | `grep -vE '^#'` | 주석으로 시작하지 않는 행을 선택한다. |

정규표현식은 입력 자료의 문법적 특징을 검사할 수 있지만 생물학적 의미까지 판단하지 않는다. 예를 들어 좌표가 숫자로 이루어져 있다는 사실은 시작 좌표가 끝 좌표보다 작다는 조건을 보장하지 않는다. 이러한 조건은 awk 또는 Python 등의 계산과 함께 검사한다.

```bash
printf 'chr1\t10\t20\nchr1\t30\t25\n' |
    awk -F '\t' '$2 ~ /^[0-9]+$/ && $3 ~ /^[0-9]+$/ && $2 < $3'
```

예상 결과는 첫 행이다. 복잡한 파일 형식은 전용 파서를 우선 검토한다.

## 패턴의 경계와 이스케이프: 작은 차이, 다른 결과

고정 문자열 `A.1`을 찾으려는 경우 마침표를 이스케이프하거나 `grep -F`를 사용한다. 행 전체가 정확히 일치해야 한다면 `-x`를 추가한다. 대괄호 안팎에서 기호의 의미가 달라지며 Shell의 인용부호 처리와 Regex 엔진의 처리를 별도로 생각해야 한다.

```bash
printf '%s\n' A.1 AB1 XA.1 | grep -Fx 'A.1'
```

```text
A.1
```

| 목적 | ERE 패턴 | 일치 예 |
|---|---|---|
| 마침표 그대로 | `\.` | `.` |
| 하이픈 그대로 | `[-A-Z]` (C locale) | `-` 또는 대문자 |
| 숫자 아닌 문자 | `[^0-9]` | `A` |
| 빈 행 | `^$` | 길이 0인 행 |

## 동일 데이터에 대한 검색·추출·치환 비교

```bash
printf '%s\n' 'sample=RNA01' 'sample=DNA12' 'sample=invalid' > records.txt
grep -E '^sample=(RNA|DNA)[0-9]{2}$' records.txt
grep -oE '(RNA|DNA)[0-9]{2}' records.txt
sed -nE 's/^sample=((RNA|DNA)[0-9]{2})$/\1/p' records.txt
```

첫 명령은 원래 행 두 개를 출력한다. 두 번째와 세 번째 명령은 이 데이터에서 RNA01과 DNA12를 각각 출력한다. 그러나 두 번째 명령은 행 전체 형식을 요구하지 않으므로 임의 문자열 내부에서 발견된 식별자도 출력할 수 있다. 세 번째 명령은 행 전체 형식을 확인하고 캡처한 부분만 출력한다. 같은 결과가 나온 예제라도 세 명령의 의미가 같은 것은 아니다.

## 테스트 데이터 설계와 엔진 선택

정규표현식의 검증은 정상 입력뿐 아니라 잘못된 접두사, 과도한 길이, 빈 문자열, 대소문자, 특수문자 등 경계 사례를 포함한다. 예를 들어 식별자의 형식을 검사할 때 부분 일치와 전체 일치를 반드시 구분한다.

```bash
printf '%s\n' RNA01 RNA1 RNA001 xRNA01 RNA01x '' |
    LC_ALL=C grep -xE '(RNA|DNA)[0-9]{2}'
```

```text
RNA01
```

가능한 경우 고정 문자열 검색을 선택하고, 기본적인 반복과 선택에는 ERE를 우선 검토한다. Lookaround처럼 ERE에서 지원하지 않는 기능이 필요하다면 PCRE 또는 Python 등을 선택하고 지원 여부를 확인한다. 복잡한 반복 구조를 신뢰할 수 없는 대량 입력에 적용하기 전에는 실행 비용과 시간 제한도 고려한다.
