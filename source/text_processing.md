# Part III. 텍스트 및 데이터 처리

## 파일 내용 확인

Linux에서는 파일을 수정하지 않고 내용을 확인하는 다양한 명령어를 제공한다. 작은 텍스트 파일이라면 전체 내용을 화면에 출력하는 것으로 충분하지만, 수 GB 크기의 로그 또는 과학 데이터 파일이라면 일부 내용만 확인하거나 필요한 위치로 이동하면서 살펴보는 것이 효율적이다.

![Figure II-4. Functional grouping of file viewing tools](assets/viewing-map.png){width=95%}

| Command | Purpose | Typical usage |
|---|---|---|
| `cat` | 전체 내용 출력 및 연결 | 작은 텍스트 파일 |
| `less` | 대화형 탐색 | 큰 텍스트 파일 |
| `head` | 앞부분 확인 | Header 검사 |
| `tail` | 뒷부분 확인 | 최근 로그 및 실행 결과 |
| `od` | 바이트 수준 확인 | Binary Data 검사 (후속 Entry) |
| `xxd` | Hexadecimal 표현 | 내부 구조 조사 (후속 Entry) |

### cat — 파일 내용 출력 및 연결 {#cmd-cat}

`cat`은 하나 이상의 파일 내용을 순서대로 표준 출력에 전달하는 GNU Coreutils 명령어이다. 이름은 concatenate에서 유래한다. 파일 내용을 화면에 출력할 때 자주 사용하지만 여러 파일을 연결하거나 다른 명령어에 데이터를 전달하는 데에도 사용할 수 있다.

**사용 형식:** `cat [OPTIONS] [FILE...]`

| 옵션 | 설명 |
|---|---|
| `-n` | 모든 출력 행에 번호를 표시한다. |
| `-b` | 비어 있지 않은 행에만 번호를 표시한다. |
| `-s` | 연속된 빈 행을 하나로 줄인다. |
| `-T` | Tab 문자를 `^I`로 표시한다. |
| `-E` | 각 행 끝에 `$`를 표시한다. |

파일의 내용을 확인한다. 임시 작업 디렉터리에서 다음 예제를 실행한다.

```bash
printf 'A\nB\n' > samples.txt
cat samples.txt
cat -n samples.txt
```

첫 출력은 A와 B이며, 두 번째 출력은 각각 1과 2의 행 번호를 포함한다. 두 파일의 내용을 연결하여 새로운 파일을 만들 수도 있다.

```bash
printf 'A\n' > part1.txt
printf 'B\n' > part2.txt
cat part1.txt part2.txt > combined.txt
```

TSV 파일을 다룰 때 필드 구분자가 공백인지 Tab인지 조사할 수 있다.

```bash
printf 'gene\tvalue\nTP53\t12.5\n' > expression.tsv
cat -TE expression.tsv
```

```text
gene^Ivalue$
TP53^I12.5$
```

`>`는 Shell의 연산자로 기존 출력 파일을 잘라낸다. 입력과 출력 경로를 동일하게 사용하면 데이터가 손실될 수 있다. Binary 파일을 무작정 터미널에 출력하지 않는다. GNU 옵션의 이식성은 별도로 확인한다. 관련 도구는 `less`, `head`, `tail`, `od`이다.

공식 문서: https://www.gnu.org/software/coreutils/manual/

### less — 대화형 파일 열람 {#cmd-less}

`less`는 텍스트 파일의 내용을 한 화면씩 탐색하는 외부 프로그램이다. 전체 파일을 한꺼번에 화면에 출력하는 cat과 달리 필요한 부분을 이동하면서 확인할 수 있다. 대용량 로그, 분석 결과 및 소스코드 조사에 적합하다.

**사용 형식:** `less [OPTIONS] [FILE...]`

```bash
printf 'INFO started\nERROR failed\n' > analysis.log
less analysis.log
```

| Key | Action |
|---|---|
| Space | 다음 화면 |
| `b` | 이전 화면 |
| `g` | 처음 |
| `G` | 끝 |
| `/pattern` | 문자열 검색 |
| `n` | 다음 검색 결과 |
| `q` | 종료 |

`less -N analysis.log`는 행 번호를 표시한다. Pipe 입력도 받을 수 있지만 무한 입력을 끝까지 탐색하는 것은 불가능하다. 이 예제는 대화형 터미널이 필요하며 이번 자동 테스트에서는 제외한다. 설치 및 구현 차이는 `man less`로 확인한다. 관련 도구는 `cat`, `more`, `tail`, `grep`이다.

### head — 파일 앞부분 확인 {#cmd-head}

`head`와 `tail`은 각각 파일의 앞부분과 뒷부분을 확인하는 상호 보완적인 GNU Coreutils 명령어이다. 기본적으로 10개 행을 출력한다.

![Figure II-5. Beginning and end of a text file](assets/head-tail.png){width=95%}

**사용 형식:** `head [OPTIONS] [FILE...]`

```bash
seq 1 12 > records.txt
head -n 3 records.txt
```

```text
1
2
3
```

`-n N`은 행 수를, `-c N`은 바이트 수를 지정한다(GNU). 연구 데이터의 앞부분 5개 행은 `head -n 5 expression.tsv`로 확인한다. 행 수가 생물학적 레코드 수와 같다고 가정하지 않는다. 예를 들어 FASTQ 한 레코드는 여러 행으로 구성된다. 관련 도구는 `tail`, `cat`, `less`이다. 공식 문서: https://www.gnu.org/software/coreutils/manual/

### tail — 파일 뒷부분 확인 {#cmd-tail}

**사용 형식:** `tail [OPTIONS] [FILE...]`

```bash
tail -n 3 records.txt
```

```text
10
11
12
```

분석 로그의 마지막 20개 행은 `tail -n 20 analysis.log`로 확인한다. 실행 중인 프로그램이 추가하는 로그를 지속적으로 확인하려면 다음 명령을 사용한다.

```bash
tail -f training.log
```

이는 AI Training 또는 Bioinformatics Pipeline의 모니터링에 유용하다. `-f`는 기본적으로 열린 파일을 추적하며 GNU `-F`는 이름을 추적하고 파일이 다시 생성될 때 재시도한다. Ctrl-C로 관찰을 종료한다. 로그를 관찰하는 것과 분석 프로그램 자체를 종료하는 것은 별개의 동작이다. `-n`과 `-c`는 행 및 바이트 단위를 선택한다. 대화형 follow 동작은 이번 테스트에서 제외한다. 공식 문서: https://www.gnu.org/software/coreutils/manual/



## 현대적인 파일 열람

cat의 단순 출력과 달리 bat는 구문 강조 등 사람이 읽기 좋은 표시를 제공한다. 파이프라인에서는 장식 여부를 구별한다.

| 명령어 | 역할 |
|---|---|
| `bat` | 구문 강조를 지원하는 파일 열람 |

### bat — 구문 강조를 지원하는 파일 열람 {#cmd-bat}

소스코드를 읽을 때 구문 강조와 행 번호를 제공한다. Ubuntu 패키지에서는 batcat 이름으로 설치되는 경우가 있다.

**예제**

```bash
printf 'print(1)\n' > demo.py; batcat --plain --paging=never demo.py
```

파일 내용을 확인한다. bat 또는 batcat 중 실제 설치된 이름을 사용한다. 색상 제어 문자가 기계 처리에 섞이지 않도록 주의한다.


## 파일 내용·형식·임시 작업 공간

텍스트의 행을 보는 도구와 실제 바이트를 검사하는 도구는 목적이 다르다. 임시 파일은 이름을 예측해서 만들지 말고 mktemp를 사용한다.

| 명령어 | 역할 |
|---|---|
| `tree` | 디렉터리 계층 표시 |
| `mktemp` | 충돌을 방지하는 임시 파일 생성 |
| `od` | 바이트 및 수치 표현 검사 |
| `xxd` | 16진수 덤프 생성 및 역변환 |
| `hexdump` | 바이너리의 16진수 표현 |
| `tac` | 레코드 순서를 반대로 출력 |
| `more` | 화면 단위 텍스트 조회 |
| `updatedb` | 파일명 검색 색인 갱신 |

### tree — 디렉터리 계층 표시 {#cmd-tree}

디렉터리 구조를 트리 형태로 표시한다. 큰 연구 데이터 디렉터리에서는 깊이를 제한하는 것이 좋다.

**예제**

```bash
tree -L 2 .
```

두 단계까지 표시한다. 별도 패키지가 필요할 수 있다.

### mktemp — 충돌을 방지하는 임시 파일 생성 {#cmd-mktemp}

예측하기 어려운 이름으로 임시 파일이나 디렉터리를 실제 생성한다. `-d`는 디렉터리를 생성한다.

**예제**

```bash
scratch=$(mktemp -d)
printf '%s\n' "$scratch"
rmdir -- "$scratch"
```

생성한 빈 임시 디렉터리의 경로를 출력하고 제거한다. `-u`로 이름만 만드는 방식은 경쟁 조건을 유발할 수 있다.

**충돌 없는 작업 디렉터리**

예측 가능한 고정 임시 파일명은 동시 실행 충돌이나 잘못된 파일 접근을 초래할 수 있다. mktemp -d는 임시 디렉터리를 생성한다.

```bash
d=$(mktemp -d) || exit 1
printf "%s\n" sample > "$d/input.txt"
cat "$d/input.txt"
rm -- "$d/input.txt"
rmdir -- "$d"
```

sample이 출력된다. 정리하는 대상은 방금 생성한 경로로 제한한다. 장시간 스크립트에서는 trap과 함께 사용할 수 있다.

### od — 바이트 및 수치 표현 검사 {#cmd-od}

파일 바이트를 8진수, 16진수 등으로 표시한다. 텍스트에서 보이지 않는 문자와 바이너리 헤더 조사에 유용하다.

**예제**

```bash
printf 'A\n' | od -An -tx1
```

41 0a가 표시된다. -An은 주소를 생략하고 -tx1은 1바이트 단위 16진수이다.

**동작 원리와 활용**

파일 내용을 문자로 해석하기 전에 실제 바이트를 확인하는 도구이다. `-An`은 주소 표시를 생략하고 `-tx1`은 바이트 단위 16진수로 표시한다.

```bash
printf 'A\tB\n' | od -An -tx1
```

41 09 42 0a가 표시된다. Tab은 09, LF는 0a이다.

### xxd — 16진수 덤프 생성 및 역변환 {#cmd-xxd}

바이트 오프셋과 16진수 및 문자 표현을 함께 표시한다. `-r`은 지원 형식의 덤프를 바이트로 복원할 수 있다.

**예제**

```bash
printf 'ABC' | xxd -p
```

414243이 출력된다. 덤프에서 복원할 때는 대상 파일을 덮어쓰지 않도록 새 경로를 사용한다.

**16진수 표현과 원래 바이트**

-p는 주소와 문자 열을 제외한 단순 16진수 표현을 출력한다. -r -p는 그 표현을 바이트로 복원한다.

```bash
printf ABC | xxd -p
printf 414243 | xxd -r -p
```

첫 출력은 414243이고 두 번째 출력은 ABC이다. 16진수 표기는 인코딩이나 암호화와 구별해야 한다.

### hexdump — 바이너리의 16진수 표현 {#cmd-hexdump}

파일의 바이트와 주소를 확인한다. `-C`는 16진수 및 ASCII 표현을 함께 표시한다.

**예제**

```bash
printf 'ABC\n' | hexdump -C
```

41 42 43 0a가 포함된 덤프가 표시된다. 바이너리의 의미 자체를 해석하는 도구는 아니다.

**파일의 바이트 조사**

-C는 주소, 16진수 바이트, 인쇄 가능한 문자 표현을 함께 보여준다. 파일 형식을 추측할 때 앞부분만 제한하여 관찰할 수 있다.

```bash
printf "AB\n" > demo.bin
hexdump -C -n 16 demo.bin
```

41 42 0a가 나타난다. 데이터의 자료형이나 숫자의 Endianness는 바이트 관찰만으로 자동 확정되지 않는다.

### tac — 레코드 순서를 반대로 출력 {#cmd-tac}

기본적으로 줄의 순서를 역순으로 출력한다. 각 행의 문자 순서를 뒤집는 rev와 다르다.

**예제**

```bash
printf '%s\n' first second third | tac
```

third, second, first 순서로 출력된다.

### more — 화면 단위 텍스트 조회 {#cmd-more}

터미널에서 긴 텍스트를 화면 단위로 읽는다. 대화형 검색과 이동 기능이 더 풍부한 less도 비교한다.

**예제**

```bash
more README.md
```

Space로 다음 화면, q로 종료한다. 터미널 유무에 따라 동작이 달라질 수 있다.

### updatedb — 파일명 검색 색인 갱신 {#cmd-updatedb}

locate가 사용하는 데이터베이스를 갱신한다. 시스템 전체 갱신은 권한, 제외 경로 및 설정에 영향을 받는다.

**예제**

```bash
updatedb --help
```

현재 구현의 갱신 옵션을 확인한다. 실제 시스템 전체 갱신은 이 예제에서 수행하지 않는다.

**참고자료**

https://www.gnu.org/software/coreutils/manual/ — 해당 도구의 구현 및 설치 버전에 맞는 매뉴얼과 함께 확인한다.




## 문자열 검색과 필터링

텍스트 처리에서 검색은 데이터를 읽고 필요한 레코드를 선택하는 첫 단계이다. 연구 로그에서 실패한 작업을 찾거나, 유전자 목록에서 특정 식별자를 찾거나, 여러 프로그램 파일에서 함수 이름을 조사하는 것이 대표적인 예이다. 검색과 파일 탐색은 구분해야 한다. `find`는 파일 이름과 속성을 조사하지만 `grep`은 파일의 내용을 조사한다. `rg`는 여러 파일을 효율적으로 탐색하며 내용을 검색하고, `zgrep`은 압축 파일을 풀어 검색하는 데 편리하다.

| 명령어 | 검색 대상 | 선택 기준 |
|---|---|---|
| `grep` | 텍스트 파일 또는 stdin | 범용 행 검색, 표준적인 Shell 조합 |
| `rg` | 디렉터리의 여러 텍스트 파일 | 소스코드, 빠른 재귀 검색 |
| `zgrep` | gzip 압축 텍스트 | 압축 로그나 데이터의 간단한 확인 |
| `find` | 파일 이름 및 속성 | 검색할 파일 집합 결정 |

![그림. 파일 탐색과 내용 검색의 차이](assets/search-map.png){width=95%}

### grep — 패턴에 일치하는 행 검색 {#cmd-grep}

`grep`은 입력을 행 단위로 조사하여 패턴에 일치하는 행을 표준 출력으로 전달한다. 원본 파일을 수정하지 않으므로 데이터 탐색 및 Pipeline의 첫 단계로 활용하기에 적합하다. 검색 결과 전체 행이 필요한지, 일치하는 부분만 필요한지, 결과 존재 여부만 필요한지에 따라 옵션을 선택한다.

**사용 형식**

```bash
grep [OPTIONS] PATTERN [FILE...]
```

**기본 예제**

다음 파일을 준비한다. 이후 예제도 동일한 합성 로그를 사용한다.

```bash
printf '%s\n' 'INFO sample_01 started' 'ERROR sample_02 timeout' 'WARN sample_03 slow' 'ERROR sample_04 timeout' > run.log
grep 'ERROR' run.log
```

```text
ERROR sample_02 timeout
ERROR sample_04 timeout
```

| 목적 | 옵션 | 설명 |
|---|---|---|
| 패턴 방식 | `-F` | 고정 문자열 검색 |
| 패턴 방식 | `-E` | 확장 정규표현식(ERE) |
| 패턴 방식 | `-P` | PCRE 지원 빌드에서 Perl 호환 패턴 |
| 대소문자 | `-i` | 대소문자 차이를 무시 |
| 반전 | `-v` | 일치하지 않는 행 선택 |
| 출력 | `-n` | 행 번호 표시 |
| 출력 | `-o` | 일치하는 비어 있지 않은 부분만 출력 |
| 출력 | `-c` | 일치하는 행의 수 |
| 출력 | `-l` | 일치하는 파일 이름만 출력 |
| 문맥 | `-A 2`, `-B 2`, `-C 2` | 뒤, 앞, 양쪽의 문맥 2행 |
| 재귀 | `-r` | 디렉터리 아래의 파일 검색 |
| 조건 검사 | `-q` | 출력 없이 종료 상태로 검사 |

`grep -c`는 일치 횟수가 아니라 일치하는 행의 수를 세는 점에 주의한다. 한 행에 같은 문자열이 여러 번 나타나더라도 한 행으로 계산한다.

```bash
printf '%s\n' 'AA AA' 'BB' | grep -c AA
printf '%s\n' 'AA AA' 'BB' | grep -o AA | wc -l
```

```text
1
2
```

**정규표현식 활용**

```bash
grep -oE 'sample_[0-9]+' run.log
```

```text
sample_01
sample_02
sample_03
sample_04
```

`-o`는 전체 로그 행 대신 식별자 부분만 출력한다. 패턴의 작은따옴표는 Shell의 해석을 막는다. 고정 문자열에 마침표 또는 대괄호가 포함되면 `-F`를 선택하는 것이 편리하다.

```bash
printf '%s\n' 'v1.2' 'v1x2' | grep -F 'v1.2'
```

```text
v1.2
```

**다른 명령어와의 조합**

```bash
grep '^ERROR ' run.log | awk '{print $3}' | sort | uniq -c
```

```text
      2 timeout
```

`grep`이 오류 레코드를 선택하고 `awk`가 원인 필드를 추출한다. `sort`는 동일 값이 연속되도록 정렬하며 `uniq -c`는 연속된 레코드의 수를 센다. 실제 로그 형식이 변경되면 세 번째 필드가 오류 원인이라는 가정도 확인해야 한다.

**주의사항**

일반적인 GNU grep 종료 상태는 일치 0, 불일치 1, 오류 2이다. `-q`는 일치가 발견되면 오류가 있더라도 성공할 수 있으므로 입력 전체의 무결성 확인에는 적합하지 않다. 패턴이 `-`로 시작하면 `grep -e "$pattern" file` 또는 `grep -- "$pattern" file`처럼 옵션과 구별한다. 바이너리 파일과 Locale에 따른 동작 차이에도 유의한다.

공식 참고자료: https://www.gnu.org/software/grep/manual/

### rg — 여러 파일의 빠른 내용 검색 {#cmd-rg}

ripgrep의 실행 명령은 `rg`이다. 디렉터리를 재귀적으로 검색하는 작업에 적합하며 기본적으로 숨김 파일, 무시 규칙에 해당하는 파일 및 바이너리 파일을 피하는 특성이 있다. 이러한 기본값 덕분에 소스코드 검색이 편리하지만 연구 데이터의 전수 조사에는 누락을 만들 수 있다.

```bash
rg -n 'ERROR' run.log
```

```text
2:ERROR sample_02 timeout
4:ERROR sample_04 timeout
```

| 옵션 | 설명 |
|---|---|
| `-n` | 행 번호 표시 |
| `-F` | 고정 문자열 검색 |
| `-i` | 대소문자 무시 |
| `-g '*.py'` | 파일 경로 패턴으로 제한 |
| `--hidden` | 숨김 파일 포함 |
| `--no-ignore` | 무시 규칙 적용하지 않음 |
| `-P` | 지원되는 빌드에서 PCRE2 사용 |

```bash
rg -n -g '*.py' 'import numpy' .
```

프로젝트 아래의 Python 파일 중 해당 문자열을 검색한다. 검색 범위를 넓힐 때 `--hidden`과 `--no-ignore`는 서로 다른 역할을 하므로 필요에 따라 함께 사용한다. 기본 정규표현식 엔진은 GNU grep의 ERE 또는 PCRE와 동일하지 않으며 Lookaround와 Backreference는 기본 엔진에서 지원하지 않는다.

Ubuntu에서 별도 설치가 필요할 수 있다. 패키지 이름은 `ripgrep`이다. 공식 참고자료: https://github.com/BurntSushi/ripgrep

### zgrep — gzip 압축 텍스트 검색 {#cmd-zgrep}

`zgrep`은 gzip 압축 데이터를 검색할 때 임시로 전체 압축 해제 파일을 저장하지 않아도 되도록 한다. 압축 데이터는 검색 과정에서 해제되므로 색인 검색은 아니며, 대용량 파일에서는 CPU 및 I/O 비용이 발생한다.

```bash
gzip -c run.log > run.log.gz
zgrep -n 'ERROR' run.log.gz
```

```text
2:ERROR sample_02 timeout
4:ERROR sample_04 timeout
```

`gzip -dc run.log.gz | grep -n ERROR`도 유사한 역할을 한다. 이 방식은 해제 과정과 검색 과정의 종료 상태를 각각 조사할 수 있다는 장점이 있다. `zgrep`의 옵션 지원은 구현에 따라 다르며 모든 grep 옵션이 동일하게 동작하는 것은 아니다. FASTQ 파일은 여러 행이 한 레코드를 구성하므로 단순 행 검색을 완전한 레코드 검증으로 간주하지 않는다.

## 텍스트 변환과 필드 처리

텍스트 편집에는 문자 치환, 행 선택, 구조화된 레코드 처리라는 서로 다른 수준이 있다. 단순한 문자 변환은 `tr`, 행 중심의 치환은 `sed`, 필드에 대한 계산과 조건 처리는 `awk`가 자연스럽다. 하나의 도구로 모든 작업을 수행할 수 있는 경우도 있지만 표현이 간결하고 의도가 명확한 도구를 선택하는 편이 유지보수에 유리하다.

| 명령어 | 기본 처리 단위 | 주요 용도 |
|---|---|---|
| `tr` | 문자 집합 | 대소문자 변환, 문자 삭제 |
| `sed` | 행과 Pattern Space | 치환, 행 선택·삭제 |
| `awk` | 레코드 및 필드 | 선택, 계산, 그룹별 집계 |
| `cut` | 필드 또는 위치 | 고정된 열 추출 |

![그림. 문자·행·필드 처리 도구의 차이](assets/text-units.png){width=95%}

### tr — 문자 변환 및 삭제 {#cmd-tr}

`tr`은 표준 입력의 문자 집합을 변환하거나 삭제한다. 파일명을 인수로 받는 일반적인 파일 처리 명령어와 달리 stdin에서 읽는다. 여러 글자로 구성된 단어를 다른 단어로 치환하는 일반적인 문자열 치환 도구는 아니다.

```bash
printf '%s\n' 'sample-01' | LC_ALL=C tr '[:lower:]' '[:upper:]'
```

```text
SAMPLE-01
```

| 옵션 | 의미 |
|---|---|
| `-d` | 지정 문자 삭제 |
| `-s` | 지정 문자들의 연속 반복 축소 |
| `-c` | 첫 번째 문자 집합의 여집합 사용 |

```bash
printf 'A\r\nB\r\n' | tr -d '\r'
printf 'A    B\n' | tr -s ' '
```

```text
A
B
A B
```

첫 번째 예제는 CR 문자를 모두 제거한다. 일반적인 CRLF 텍스트의 변환에는 활용할 수 있지만 데이터 내부의 CR도 삭제한다. 두 번째는 연속 공백을 하나로 축소한다. GNU tr의 다중 바이트 문자 지원은 제한적이므로 Unicode 문자열의 일반적인 변환에는 Python 등의 적절한 문자열 도구를 사용한다.

### sed — 행 기반 텍스트 편집 {#cmd-sed}

`sed`는 Stream Editor이다. 입력의 각 행을 Pattern Space에 읽어 들여 지정된 편집 명령을 적용하고, 기본적으로 처리한 내용을 stdout에 출력한다. 원본을 변경하지 않고 변환 결과를 먼저 검토할 수 있다는 것이 중요한 장점이다. 고급 sed 스크립트에서는 Hold Space와 여러 행을 다루는 명령도 사용한다.

**사용 형식**

```bash
sed [OPTIONS] SCRIPT [FILE...]
```

가장 널리 사용하는 편집 명령은 `s/검색패턴/대체문자열/플래그`이다. 여기서 검색 패턴과 대체 문자열은 서로 다른 문법이다.

```bash
printf '%s\n' 'RNA_01 RNA_02' | sed 's/RNA/SAMPLE/'
printf '%s\n' 'RNA_01 RNA_02' | sed 's/RNA/SAMPLE/g'
```

```text
SAMPLE_01 RNA_02
SAMPLE_01 SAMPLE_02
```

첫 번째 명령은 행의 첫 일치 부분만 변경한다. `g` 플래그를 추가하면 해당 행의 모든 일치 부분을 치환한다.

| 목적 | 표현 | 설명 |
|---|---|---|
| 치환 | `s/p/r/` | 첫 일치 부분 치환 |
| 전체 치환 | `s/p/r/g` | 행 안의 모든 일치 부분 치환 |
| 행 선택 | `-n '2,4p'` | 2~4행만 출력 |
| 행 삭제 | `/pattern/d` | 조건에 맞는 행을 결과에서 제외 |
| 정규표현식 | `-E` | ERE 사용 |
| 스크립트 | `-e`, `-f` | 명령 또는 스크립트 파일 지정 |

```bash
sed -n '2,3p' run.log
sed '/^WARN /d' run.log
```

첫 명령은 2행과 3행만 출력하며 두 번째는 WARN으로 시작하는 행을 출력에서 제거한다. `-n` 없이 `p`를 사용하면 기본 출력에 추가되어 해당 행이 두 번 출력될 수 있다.

**그룹과 치환**

```bash
printf '%s\n' SAMPLE_023 | sed -E 's/^SAMPLE_([0-9]+)$/ID-\1/'
```

```text
ID-023
```

괄호는 숫자 부분을 그룹으로 캡처하고 `\1`은 첫 번째 그룹에 일치한 문자열을 대체문자열에 삽입한다. 대체문자열의 `&`는 전체 일치 부분을 의미한다. 경로를 치환할 때는 `s|/old/path|/new/path|g`와 같이 구분자를 바꿔 읽기 쉽게 할 수 있다.

**주의사항**

`-i`는 파일을 직접 수정하는 GNU sed 옵션이다. 먼저 표준 출력으로 결과를 확인하고 필요하면 `-i.bak`처럼 백업을 남긴다. BSD sed의 `-i` 인수 규칙은 GNU sed와 다르다. 직접 수정은 링크, 권한 및 파일의 정체성에도 영향을 줄 수 있으므로 원본 연구 데이터에는 별도 결과 파일을 만드는 편이 안전하다.

공식 참고자료: https://www.gnu.org/software/sed/manual/

### awk — 레코드와 필드 기반 데이터 처리 {#cmd-awk}

`awk`는 단순한 열 추출 명령이 아니라 패턴과 동작을 결합한 프로그래밍 언어이다. 입력을 레코드로 읽고 각 레코드를 필드로 나눈 다음 조건을 검사하고 동작을 수행한다. 기본 레코드 구분자는 줄바꿈이며 기본 필드 분리는 공백의 연속을 특별히 처리한다. TSV는 `-F '\t'`로 명확히 구분자를 지정한다.

![그림. awk의 레코드 처리 모델](assets/awk-model.png){width=95%}

```bash
awk [OPTIONS] 'PATTERN { ACTION }' [FILE...]
```

| 구성 요소 | 의미 |
|---|---|
| `$0` | 전체 레코드 |
| `$1`, `$2` | 첫 번째 및 두 번째 필드 |
| `NF` | 현재 레코드의 필드 수 |
| `NR` | 지금까지 읽은 레코드 수 |
| `FNR` | 현재 파일에서의 레코드 수 |
| `FS`, `OFS` | 입력 및 출력 필드 구분자 |
| `BEGIN`, `END` | 입력 처리 전 및 후 동작 |
| `-v name=value` | awk 변수 초기화 |

**기본 예제**

```bash
printf 'gene\tgroup\tvalue\nTP53\tA\t12\nMYC\tB\t20\nEGFR\tA\t18\nMYC\tB\t10\n' > expression.tsv
awk -F '\t' 'NR > 1 {print $1, $3}' expression.tsv
```

```text
TP53 12
MYC 20
EGFR 18
MYC 10
```

`NR > 1`은 헤더 행을 제외하기 위한 조건이다. `print $1, $3`은 출력 필드 구분자를 사용하여 두 값을 표시한다. 여러 파일에 각각 헤더가 있으면 `FNR > 1`을 검토한다.

**조건 및 계산**

```bash
awk -F '\t' -v min=15 'NR > 1 && $3 >= min {print $1, $3}' expression.tsv
```

```text
MYC 20
EGFR 18
```

외부의 Shell 변수는 프로그램 문자열에 직접 끼워 넣기보다 `-v`로 전달하는 편이 안전하고 읽기 쉽다. 위 데이터의 측정값은 숫자라고 가정했다. 실제 결측치와 잘못된 형식의 문자열은 수치 비교 전에 검사해야 한다.

**그룹별 집계**

```bash
awk -F '\t' 'NR > 1 {sum[$2]+=$3; n[$2]++} END {for (g in sum) printf "%s\t%.2f\n",g,sum[g]/n[g]}' expression.tsv | LC_ALL=C sort
```

```text
A	15.00
B	15.00
```

`sum`과 `n`은 문자열 키를 사용할 수 있는 Associative Array이다. 각 그룹의 합계와 개수를 저장하고 마지막에 평균을 계산한다. 그룹 순회 순서는 보장되지 않으므로 여기서는 `sort`로 결과의 순서를 고정한다.

**주의사항**

CSV의 인용된 필드 안에 쉼표나 줄바꿈이 존재하면 단순한 `awk -F ','`로 올바르게 분석할 수 없다. TSV 또한 데이터 자체에 Tab이 포함되는 형식을 별도로 정의했다면 전용 파서가 필요하다. POSIX awk, mawk, gawk의 확장 기능은 서로 다르다. 이 예제는 기본적인 기능을 사용한다.

공식 참고자료: https://www.gnu.org/software/gawk/manual/ 및 https://pubs.opengroup.org/onlinepubs/9799919799/utilities/awk.html

## 필드 선택과 데이터 결합

파일의 열을 선택하는 작업과 서로 다른 파일을 결합하는 작업은 구분해야 한다. `cut`은 입력의 일부 필드를 선택하고, `paste`는 행의 위치를 기준으로 결합하며, `join`은 두 입력의 공통 키를 기준으로 결합한다. 행 순서가 다른 실험 데이터의 경우 `paste`가 잘못된 샘플을 연결할 수 있으므로 키 기반 결합이 필요하다.

| 명령어 | 결합/선택 기준 | 용도 |
|---|---|---|
| `cut` | 필드 번호 | 필요한 열 선택 |
| `paste` | 행 위치 | 같은 순서의 목록 병합 |
| `join` | 키 값 | 식별자가 일치하는 레코드 결합 |
| `column` | 구분자 및 표시 폭 | 사람이 보기 좋은 표로 표현 |

### cut — 지정된 필드 또는 위치 추출 {#cmd-cut}

```bash
cut -f1,3 expression.tsv
```

```text
gene	value
TP53	12
MYC	20
EGFR	18
MYC	10
```

기본 필드 구분자는 Tab이다. `-d ':' -f1`처럼 다른 구분자를 지정할 수 있고 `-b`는 바이트 위치를 지정한다. `-s`는 구분자가 없는 행의 출력을 억제한다. `cut`은 정교한 필드 계산이나 CSV 인용 규칙 처리를 지원하지 않는다. 열의 출력 순서는 입력에서 등장한 순서를 따른다. 순서를 재배열하려면 `awk`가 적합하다.

### paste — 행 위치에 따른 파일 결합 {#cmd-paste}

```bash
printf '%s\n' S01 S02 > ids.txt
printf '%s\n' 12 18 > values.txt
paste ids.txt values.txt
```

```text
S01	12
S02	18
```

기본 구분자는 Tab이며 `-d ','`로 변경할 수 있다. `-s`는 파일의 행들을 순차적으로 한 행에 이어 붙인다. 입력 행 수가 다른 경우 빈 필드가 생길 수 있으며 샘플 식별자 일치 여부를 검사하지 않는다.

### join — 공통 키를 기준으로 레코드 결합 {#cmd-join}

```bash
printf 'S01\tcontrol\nS02\ttreated\n' > groups.tsv
printf 'S02\t18\nS01\t12\n' > values.tsv
LC_ALL=C sort -k1,1 values.tsv > values.sorted.tsv
LC_ALL=C join -t $'\t' groups.tsv values.sorted.tsv
```

```text
S01	control	12
S02	treated	18
```

입력은 동일한 비교 기준으로 Join Key에 따라 정렬되어 있어야 한다. 위 예제에서 `groups.tsv`는 이미 정렬되어 있다. `-1`과 `-2`는 입력별 키 필드 번호, `-a 1`은 첫 번째 입력의 결합되지 않은 행 포함, `-v 1`은 첫 번째 입력에서 일치하지 않는 행만 출력을 의미한다. 중복 키는 여러 조합을 생성할 수 있다. 샘플당 한 행을 기대한다면 키 유일성을 먼저 검증한다.

### column — 텍스트를 보기 좋은 열로 표시 {#cmd-column}

```bash
column -t -s $'\t' expression.tsv
```

Tab으로 구분된 입력을 사람이 읽기 쉬운 정렬된 표로 표시한다. 결과는 원본 TSV와 동일한 기계 판독용 형식이 아니므로 후속 데이터 처리의 입력으로 무조건 사용하지 않는다. `column`의 옵션은 구현별 차이가 있으며 Ubuntu에서는 `bsdextrautils` 등의 패키지 설치가 필요할 수 있다. 이 예제는 현재 환경에 실행 파일이 없어 실행 검증하지 못했다.

## 정렬과 중복 제거 및 계수의 보완

`sort`는 앞 절에서 설명한 대로 순서를 바꾸는 명령어이다. 중복 제거와 집계에는 `uniq`, 행 수나 바이트 수의 측정에는 `wc`가 함께 사용된다.

| 명령어 | 역할 | 주의점 |
|---|---|---|
| `sort` | 레코드 정렬 | Locale과 정렬 키 |
| `sort -u` | 정렬 기준상 같은 레코드 제거 | 전체 행 동일 여부와 다를 수 있음 |
| `uniq` | 인접한 동일 행 처리 | 떨어져 있는 중복은 제거하지 않음 |
| `wc` | 줄바꿈, 단어, 바이트 등 계수 | 줄바꿈 수와 레코드 수는 다를 수 있음 |

### sort — 텍스트 레코드 정렬 {#cmd-sort}

`sort`는 텍스트 파일의 각 행을 지정된 기준에 따라 정렬하는 GNU Coreutils 명령어이다.

**사용 형식:** `sort [OPTIONS] [FILE...]`

```bash
printf '10\n2\n30\n1\n' > scores.txt
LC_ALL=C sort scores.txt
```

```text
1
10
2
30
```

기본적으로 문자열의 정렬 순서를 사용한다. 정확한 규칙은 Locale의 영향을 받으므로 예제에서는 C locale을 명시한다.

```bash
LC_ALL=C sort -n scores.txt
```

```text
1
2
10
30
```

![Figure III-1. Text sorting versus numerical sorting](assets/sort-comparison.png){width=95%}

| Purpose | Option | Meaning |
|---|---|---|
| 숫자 정렬 | `-n` | 수치 기준 |
| 역순 | `-r` | 정렬 순서 반전 |
| 중복 제거 | `-u` | 정렬 기준상 동일한 레코드 제거 |
| 필드 정렬 | `-k` | 정렬 키 지정 |
| 구분자 | `-t` | 필드 구분 문자 지정 |
| 검사 | `-c` | 정렬 여부 검사 |

**과학 데이터 예제.** 다음은 합성 유전자 발현량 데이터이다.

```bash
printf 'TP53\t12.5\nBRCA1\t8.2\nEGFR\t25.7\nMYC\t19.3\n' > expression.tsv
LC_ALL=C sort -t $'\t' -k2,2nr expression.tsv
```

```text
EGFR    25.7
MYC     19.3
TP53    12.5
BRCA1   8.2
```

`-k2,2nr`은 두 번째 필드만 정렬 키로 지정하고 숫자 기준 내림차순으로 정렬한다. Bash의 `$'\t'`는 Tab 문자를 전달한다. 실제 데이터의 header는 별도 처리해야 하며 CSV의 인용 필드를 단순 구분자로 올바르게 파싱할 수 있다고 가정하지 않는다. `sort -u`는 지정된 키를 기준으로 중복을 제거할 수 있으므로 서로 다른 원본 레코드가 사라질 수 있다. 원본과 다른 출력 파일을 사용한다. 대용량 입력에서는 임시 저장공간을 고려한다. 관련 명령은 `uniq`, `cut`, `awk`, `join`이다. 공식 문서: https://www.gnu.org/software/coreutils/manual/

### uniq — 연속된 동일 레코드 처리 {#cmd-uniq}

```bash
printf '%s\n' A B A A | uniq -c
```

```text
      1 A
      1 B
      2 A
```

```bash
printf '%s\n' A B A A | LC_ALL=C sort | uniq -c
```

```text
      3 A
      1 B
```

`-c`는 연속된 동일 행 수를 표시하고, `-d`는 중복 그룹을, `-u`는 반복되지 않은 행을 표시한다. 전체 중복을 처리하려면 일반적으로 먼저 정렬한다. 원래 입력 순서를 유지해야 한다면 정렬이 적합한지 확인한다.

### wc — 줄바꿈, 단어, 바이트 및 문자 수 계산 {#cmd-wc}

```bash
printf 'A B\nC\n' > words.txt
wc -l < words.txt
wc -w < words.txt
wc -c < words.txt
```

```text
2
3
6
```

`-l`은 줄바꿈 문자를 센다. 마지막 행이 줄바꿈 없이 끝나면 사람이 인식하는 행 수와 다를 수 있다. `-c`는 바이트 수, `-m`은 현재 Locale에서 해석한 문자 수를 나타낸다. 다중 바이트 문자에서는 두 값이 다르다. FASTQ의 레코드 수를 단순히 `wc -l`을 4로 나누어 결정하기 전에 해당 파일의 형식과 유효성을 확인해야 한다.

## 종합 예제 — 연구 작업의 오류 원인 집계

다음 과정은 앞서 만든 `run.log`에서 오류 종류별 발생 수를 구하는 방법이다.

![그림. 검색, 필드 추출, 정렬 및 집계](assets/log-flow.png){width=95%}

```bash
grep '^ERROR ' run.log | awk '{print $3}' | LC_ALL=C sort | uniq -c
```

```text
      2 timeout
```

이 Pipeline은 가독성이 좋지만 오류 행이 없을 때 `grep`의 상태 1을 어떻게 처리할지 결정해야 한다. 입력 로그의 형식이 고정되어 있다면 `awk '$1=="ERROR" {n[$3]++} END {for (k in n) print k,n[k]}' run.log`처럼 한 명령으로도 처리할 수 있다. 단일 도구 방식은 중간 결과의 관찰이 어려울 수 있으므로 분석 파이프라인의 유지보수성과 검증 가능성을 함께 고려한다.

공식 참고자료: https://www.gnu.org/software/coreutils/manual/ 및 https://man7.org/linux/man-pages/man1/column.1.html


## 구조화된 데이터와 변환

텍스트 행을 처리하는 도구가 CSV·JSON·YAML의 구조를 모두 이해하는 것은 아니다. 구조화된 자료는 형식에 맞는 파서를 사용한다.

| 명령어 | 역할 |
|---|---|
| `jq` | JSON 구조 검색 및 변환 |
| `yq` | YAML 구조 검색 및 변환 |
| `iconv` | 문자 인코딩 변환 |
| `locale` | 언어 및 지역 설정 조회 |
| `bc` | 임의 정밀도 수치 계산 |
| `csplit` | 패턴에 따른 파일 분할 |
| `diff3` | 세 파일의 차이 비교 |

### jq — JSON 구조 검색 및 변환 {#cmd-jq}

JSON 객체와 배열을 파싱하고 Filter를 적용한다. `-r`은 문자열 값을 JSON 인용부호 없이 출력한다.

**예제**

```bash
printf '%s\n' '{"sample":"RNA01","value":12.5}' | jq -r '.sample'
```

RNA01이 출력된다. 누락된 키와 null, 오류를 구별할 필요가 있으면 `-e` 및 명시적인 검사를 사용한다.

### yq — YAML 구조 검색 및 변환 {#cmd-yq}

동일한 실행 이름을 쓰는 여러 구현이 있어 문법을 확인해야 한다. Mike Farah 구현과 Python 기반 yq의 옵션 및 출력 방식이 다를 수 있다.

**예제**

```bash
yq --version
```

설치된 구현을 먼저 확인한다. 구현이 확인되기 전에는 다른 yq의 명령을 그대로 사용하지 않는다.

**동작 원리와 활용**

YAML의 구조를 기준으로 값을 조회한다. Mike Farah yq와 Python 기반 yq는 옵션과 구현이 다르므로 먼저 설치된 구현을 확인한다. 다음은 Mike Farah v4 기준이다.

```bash
printf 'sample: RNA01\n' | yq '.sample' -
```

RNA01을 출력한다. 해당 구현이 설치된 환경에서 검증한다.

### iconv — 문자 인코딩 변환 {#cmd-iconv}

텍스트의 문자 인코딩을 변환한다. 인코딩을 모르는 파일에 임의로 적용하지 않고 원본을 보존한다.

**예제**

```bash
printf 'ABC' | iconv -f UTF-8 -t UTF-16LE | od -An -tx1
```

41 00 42 00 43 00이 출력된다. 변환 실패 또는 표현 불가능한 문자를 별도로 처리한다.

**동작 원리와 활용**

문자 인코딩을 변환하는 도구이지 텍스트의 언어를 번역하는 도구가 아니다. 입력 인코딩을 잘못 지정하면 오류 또는 잘못된 결과가 발생한다.

```bash
printf 'A\n' | iconv -f UTF-8 -t UTF-16LE | od -An -tx1
```

41 00 0a 00이 표시된다. UTF-16LE의 바이트 배열이다.

### locale — 언어 및 지역 설정 조회 {#cmd-locale}

문자 분류, 정렬, 숫자 표기 등에 영향을 주는 Locale을 조회한다.

**예제**

```bash
locale
```

LANG 및 LC_* 설정이 출력된다. `LC_ALL=C sort ...`는 ASCII 중심의 재현 가능한 바이트 정렬에 유용하다.

**정렬 및 문자 처리 환경**

Locale은 정렬 순서와 문자 클래스 해석에 영향을 준다. 실행 결과의 재현성을 위해 필요한 경우에만 C Locale을 명시한다.

```bash
locale
printf "b\nA\na\n" | LC_ALL=C sort
```

C Locale에서는 A, a, b 순서로 정렬된다. 자연어에 적합한 정렬과 바이트 기준의 재현 가능한 정렬은 목적이 다르다.

### bc — 임의 정밀도 수치 계산 {#cmd-bc}

소수 계산과 수식 평가를 수행하는 계산 언어이다. 정수 Shell 산술과 달리 scale로 소수 자릿수를 지정할 수 있다.

**예제**

```bash
printf 'scale=3; 1/8\n' | bc
```

.125가 출력된다. 복잡한 과학 계산은 검증된 수치 라이브러리를 이용한다.

**동작 원리와 활용**

정수 또는 임의 정밀도 십진 연산을 수행한다. `scale`은 나눗셈 결과의 소수 자릿수를 제어한다. 부동소수점 라이브러리와 결과가 항상 같지는 않다.

```bash
printf 'scale=4; 1/3\n' | bc
```

일반적인 GNU bc 출력은 .3333이다. 설치 환경에서 확인한다.

### csplit — 패턴에 따른 파일 분할 {#cmd-csplit}

지정한 패턴이나 행 번호를 기준으로 파일을 여러 조각으로 나눈다. 단순 크기 분할의 split과 구별한다.

**예제**

```bash
printf 'A\nSECTION\nB\n' > demo.txt
csplit -f part- demo.txt '/^SECTION$/'
```

part-00과 part-01을 만들며 각 조각의 바이트 수를 출력한다. 새 임시 디렉터리에서 실행한다.

### diff3 — 세 파일의 차이 비교 {#cmd-diff3}

공통 조상과 두 수정 버전의 차이를 확인한다. 두 파일 비교용 diff와 달리 세 방향 병합에 유용하다.

**예제**

```bash
diff3 mine.txt base.txt theirs.txt
```

세 텍스트 파일의 차이를 표시한다. `-m` 병합 출력의 충돌 표시를 검토한 뒤 별도 파일에 저장한다.

**참고자료**

https://www.gnu.org/software/coreutils/manual/ — 해당 도구의 구현 및 설치 버전에 맞는 매뉴얼과 함께 확인한다.

