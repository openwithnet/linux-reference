## 파일 분할과 데이터 흐름

대용량 파일을 여러 조각으로 나누는 작업과 실행 결과를 파일 및 화면에 동시에 전달하는 작업은 서로 다른 문제이다. `split`은 파일을 분할하고, `tee`는 입력 스트림을 복제한다. 분할 파일의 순서와 무결성을 유지해야 원본을 정확하게 복원할 수 있다.

| 명령어 | 처리 대상 | 사용 목적 |
|---|---|---|
| `split` | 파일 또는 입력 스트림 | 크기 또는 행 수에 따라 분할 |
| `cat` | 여러 파일 | 순서대로 연결 |
| `tee` | 표준 입력 | 출력과 파일 저장을 동시에 수행 |

### split — 파일 분할 {#cmd-split}

`split`은 큰 파일을 작은 파일로 나누는 Utility이다. 전송 크기에 제한이 있거나 데이터를 여러 작업 단위로 분리해야 할 때 활용한다. 행 단위 분할은 레코드 경계를 보존하지만, 바이트 단위 분할은 행이나 UTF-8 문자 중간에서도 끊어질 수 있다. FASTQ와 같이 여러 행이 하나의 레코드를 이루는 형식은 단순 행 단위 분할에도 주의해야 한다.

**사용 형식**

```bash
split [OPTIONS] [INPUT [PREFIX]]
```

| 옵션 | 설명 |
|---|---|
| `-l N` | N행씩 분할 |
| `-b SIZE` | 지정한 바이트 크기로 분할 |
| `-d` | 숫자 접미사 사용 |
| `-a N` | 접미사 길이 지정 |

**예제**

```bash
printf '%s\n' A B C D E > records.txt
split -l 2 -d -a 2 records.txt chunk_
cat chunk_00 chunk_01 chunk_02
```

```text
A
B
C
D
E
```

조각을 생성할 때 전용 디렉터리를 사용하면 이전 실행의 조각이 섞이는 문제를 예방할 수 있다. 복원 시에는 이름 순서와 누락 여부를 확인한다. 관련 명령어: `cat`, `wc`, `sha256sum`.

### tee — 출력의 복제 및 저장 {#cmd-tee}

`tee`는 표준 입력을 표준 출력과 지정된 파일에 동시에 전달한다. 분석 결과를 화면에서 보면서 기록하거나 Pipeline의 중간 결과를 보존할 때 유용하다.

```bash
printf '%s\n' sample_01 sample_02 | tee samples.log | wc -l
cat samples.log
```

```text
2
sample_01
sample_02
```

기본적으로 파일을 덮어쓰며 `-a`는 이어 쓴다. stderr는 기본적으로 입력에 포함되지 않는다. 오류 메시지까지 기록하려면 `2>&1`을 적절한 위치에 둔다. Bash에서 Pipeline의 실패 여부는 `pipefail`을 고려해야 한다.

```bash
set -o pipefail
printf '%s\n' 'analysis complete' | tee -a run.log
```

## 파일 묶기, 압축 및 무결성

여러 파일을 하나의 Archive에 묶는 것과 데이터의 표현을 압축하는 것은 별개의 작업이다. `tar`는 여러 파일의 이름과 Metadata를 포함한 Archive를 만들고, `gzip`, `bzip2`, `xz`, `zstd`는 데이터 스트림을 압축한다. `.tar.gz`는 두 작업을 조합한 결과이다.

![그림. Archive와 압축의 관계](assets/archive-flow.png){width=94%}

## Archive와 압축 도구의 선택

| 도구 | 주요 역할 | 선택 기준 |
|---|---|---|
| `tar` | 여러 파일 묶기 | 디렉터리 구조 및 Metadata 보존 |
| `gzip` | 압축 | 광범위한 호환성 |
| `bzip2` | 압축 | 기존 bz2 자료 처리 |
| `xz` | 압축 | 높은 압축률을 우선할 때 검토 |
| `zstd` | 압축 | 속도와 압축률 사이의 균형 |

압축률과 속도는 데이터의 성격, 압축 수준, CPU, 메모리에 따라 달라진다. 이미 압축된 JPEG나 gzip 파일은 다시 압축해도 이득이 작을 수 있다. 생명과학의 FASTQ 파일은 gzip 기반 배포가 흔하지만 임의 접근이 필요한 경우에는 BGZF 등 별도 형식이 필요할 수 있다.

### tar — 파일 및 디렉터리 묶기 {#cmd-tar}

`tar`는 여러 파일을 하나의 Archive로 관리한다. Archive에는 파일 데이터뿐 아니라 이름, 권한, 시간 정보 등도 포함될 수 있다. 다만 모든 파일시스템 속성이 기본 설정에서 완전히 보존되는 것은 아니다.

| 옵션 | 설명 |
|---|---|
| `-c` | 새 Archive 생성 |
| `-t` | Archive 내용 조회 |
| `-x` | Archive 추출 |
| `-f FILE` | Archive 파일 지정 |
| `-z` | gzip 사용 |
| `-j` | bzip2 사용 |
| `-J` | xz 사용 |
| `-C DIR` | 작업 디렉터리 변경 |
| `-v` | 처리하는 파일 표시 |

**기본 예제**

```bash
mkdir -p experiment
printf '%s\n' 'sample_01' > experiment/ids.txt
tar -czf experiment.tar.gz experiment/
tar -tzf experiment.tar.gz
```

```text
experiment/
experiment/ids.txt
```

추출하기 전에 목록을 확인하고 비어 있는 별도 디렉터리에서 추출한다.

```bash
mkdir restored
tar -xzf experiment.tar.gz -C restored
cmp experiment/ids.txt restored/experiment/ids.txt
```

`cmp`의 종료 상태가 0이면 두 파일의 내용이 동일하다. 신뢰하지 않는 Archive에는 위험한 경로나 링크, 과도하게 큰 데이터가 포함될 수 있다. 관리자 권한으로 무분별하게 추출하지 않는다. 공식 문서: https://www.gnu.org/software/tar/manual/

### gzip — gzip 형식의 압축 및 해제 {#cmd-gzip}

`gzip`은 파일의 데이터를 gzip 형식으로 압축한다. 기본 파일 처리에서는 성공 시 원본이 압축 파일로 대체될 수 있으므로 연구 원본을 보존할 때 `-c` 또는 `-k`를 활용한다.

| 옵션 | 설명 |
|---|---|
| `-c` | 결과를 표준 출력으로 전달 |
| `-d` | 압축 해제 |
| `-k` | 입력 파일 보존 |
| `-t` | 압축 데이터의 무결성 검사 |
| `-1`, `-9` | 빠른 압축, 높은 압축 수준 |

```bash
printf '%s\n' 'sample_01' > ids.txt
gzip -c ids.txt > ids.txt.gz
gzip -t ids.txt.gz
gzip -dc ids.txt.gz
```

```text
sample_01
```

`gzip -t`는 압축 스트림의 내부 오류를 검사하지만 원본의 출처나 진위를 검증하지 않는다. `zgrep`과 함께 압축 로그를 검색할 수 있다. 공식 문서: https://www.gnu.org/software/gzip/manual/

### bzip2 — bzip2 형식의 압축 및 해제 {#cmd-bzip2}

`.bz2` 파일을 생성하거나 해제한다. 특히 기존 데이터와 소프트웨어 Archive를 다룰 때 필요한 도구이다. `-c`는 표준 출력, `-d`는 해제, `-k`는 원본 보존, `-t`는 무결성 검사이다.

```bash
bzip2 -c ids.txt > ids.txt.bz2
bzip2 -dc ids.txt.bz2
```

```text
sample_01
```

**원본 보존과 압축 검사**

-c를 사용하면 압축된 데이터를 표준 출력으로 전달하고 원본을 유지할 수 있다. -t는 압축 스트림을 검사한다.

```bash
printf "sample\n" > demo.txt
bzip2 -c demo.txt > demo.txt.bz2
bzip2 -t demo.txt.bz2
bzip2 -dc demo.txt.bz2
```

sample이 출력된다. 압축 스트림이 정상이라는 사실은 원래 연구 데이터의 과학적 타당성을 증명하지 않는다.

### xz — xz 형식의 압축 및 해제 {#cmd-xz}

`xz`는 LZMA2 기반 압축을 제공한다. 높은 압축 수준은 처리 시간과 메모리 요구량을 늘릴 수 있다. 대용량 데이터에서는 실제 데이터로 성능을 측정한 뒤 설정을 선택한다.

```bash
xz -c ids.txt > ids.txt.xz
xz -dc ids.txt.xz
```

```text
sample_01
```

`-t`는 검사, `-T N`은 스레드 수 지정이다. 파일 및 구현에 따라 병렬 처리의 효과가 다르다.

### zstd — Zstandard 압축 {#cmd-zstd}

`zstd`는 다양한 압축 수준과 높은 처리량을 제공하는 압축 도구이다. 반복적으로 데이터를 압축하거나 해제하는 연구 Pipeline에서 고려할 수 있다. 배포판에서 별도 패키지 설치가 필요할 수 있다.

```bash
zstd -q -c ids.txt > ids.txt.zst
zstd -q -dc ids.txt.zst
```

```text
sample_01
```

`-t`는 검사, `-3`과 `-10` 등은 압축 수준, `-T N`은 압축 스레드 수 지정이다. `tar --zstd`는 지원하는 GNU tar와 zstd가 설치된 환경에서 사용할 수 있다.

## 데이터 무결성 검사

파일이 정상적으로 복사되었는지 확인하려면 파일 이름이나 크기만 비교하는 것으로는 부족하다. Checksum이나 Hash는 파일의 바이트로부터 계산된 값을 제공한다. 다만 Hash가 일치한다는 사실만으로 데이터의 출처나 과학적 타당성이 증명되는 것은 아니다.

| 명령어 | 방식 | 권장 용도 |
|---|---|---|
| `cksum` | 기본 CRC 및 바이트 수 | 우발적인 전송 오류 확인 |
| `md5sum` | MD5 | 기존 시스템과의 호환성, 비적대적 오류 확인 |
| `sha256sum` | SHA-256 | 일반적인 무결성 Manifest |

### cksum — Checksum 계산 {#cmd-cksum}

기본 `cksum`은 POSIX CRC 값과 바이트 수를 출력한다. 암호학적인 위변조 방지 수단으로 사용하지 않는다.

```bash
printf 'abc' > sample.txt
cksum sample.txt
```

```text
1219131554 3 sample.txt
```

**동작 원리와 활용**

기본 CRC는 전송 중 우발적 오류를 찾는 데 유용하지만 암호학적 무결성이나 인증을 보장하지 않는다. 보안 관련 비교에는 SHA-256 등 적합한 알고리즘을 선택한다.

```bash
printf abc | cksum
```

CRC 값과 바이트 수 3이 출력된다.

### md5sum — MD5 Hash 계산 {#cmd-md5sum}

MD5는 기존 데이터 제공자가 배포한 Hash를 확인하는 데 유용하지만 충돌 공격에 취약하므로 새로운 보안 목적에는 사용하지 않는다.

```bash
md5sum sample.txt
```

```text
900150983cd24fb0d6963f7d28e17f72  sample.txt
```

**체크섬 목록으로 검사**

MD5는 우발적인 데이터 변경 확인에 사용할 수 있지만 충돌 내성이 필요한 보안 목적에는 부적절하다.

```bash
printf "sample\n" > demo.txt
md5sum demo.txt > demo.md5
md5sum -c demo.md5
```

demo.txt: OK가 출력된다. 공격자가 변경할 수 있는 환경에서는 신뢰 가능한 SHA-256 목록이나 디지털 서명이 필요하다.

### sha256sum — SHA-256 Hash 계산 및 검사 {#cmd-sha256sum}

`sha256sum`은 SHA-256 Hash를 계산하거나 `-c` 옵션으로 기록된 Hash와 현재 파일을 비교한다. 데이터 수집 단계에서 Manifest를 기록하면 후속 복사 및 분석 단계의 파일 변경 여부를 확인할 수 있다.

```bash
sha256sum sample.txt > checksums.txt
sha256sum -c checksums.txt
```

```text
sample.txt: OK
```

**실무 활용**

```bash
find experiment -type f -print0 | sort -z | xargs -0 -r sha256sum > experiment.sha256
sha256sum -c experiment.sha256
```

GNU 도구를 기준으로 작성한 예이다. 파일명에 공백이 있어도 안전하게 전달하도록 NUL 구분자를 사용한다. Manifest는 탐색 대상 밖에 작성하며, 실행 중 데이터가 변경되지 않도록 한다. 공격자가 파일과 Manifest를 동시에 바꿀 수 있는 상황에서는 신뢰할 수 있는 별도 채널이나 전자서명이 필요하다. 공식 문서: https://www.gnu.org/software/coreutils/manual/


## 압축 파일의 열람과 교환

gzip은 스트림 압축이고 zip은 여러 파일의 묶기와 압축을 동시에 제공한다. 해제 전 목록을 확인한다.

| 명령어 | 역할 |
|---|---|
| `zip` | ZIP Archive 생성 |
| `unzip` | ZIP Archive 열람과 해제 |
| `zcat` | gzip 압축 내용을 표준 출력으로 전달 |
| `gunzip` | gzip 압축 해제 |

### zip — ZIP Archive 생성 {#cmd-zip}

여러 파일을 압축 Archive에 넣는다. -r은 디렉터리 재귀 처리, -T는 Archive 검사이다.

**예제**

```bash
printf 'sample\n' > a.txt; zip demo.zip a.txt
```

demo.zip에 a.txt가 들어간다. 기존 Archive에 같은 이름의 파일을 추가하면 갱신될 수 있다.

**압축 파일의 내용 확인**

ZIP은 여러 파일을 한 Archive에 넣으면서 압축할 수 있다. tar와 별도 압축 프로그램의 조합과 달리 Archive 자체가 압축 형식을 제공한다.

```bash
printf "sample\n" > demo.txt
zip demo.zip demo.txt
unzip -l demo.zip
```

Archive에 demo.txt가 들어 있는 것을 확인한다. 신뢰할 수 없는 Archive는 바로 풀지 말고 먼저 목록과 경로를 확인한다.

### unzip — ZIP Archive 열람과 해제 {#cmd-unzip}

ZIP 내부 목록을 조사하거나 압축을 해제한다. -l은 목록, -t는 무결성 검사, -d는 출력 경로이다.

**예제**

```bash
unzip -l demo.zip
```

앞서 만든 Archive의 파일 목록이 표시된다. 신뢰하지 않는 Archive는 격리된 새 디렉터리에서 검사한다.

**검사와 별도 경로에 풀기**

-t는 Archive 검사를, -l은 목록을 표시한다. -d는 추출 위치를 지정한다. 직접 생성한 demo.zip으로 실습한다.

```bash
unzip -t demo.zip
d=$(mktemp -d)
unzip demo.zip -d "$d"
cat "$d/demo.txt"
```

sample이 출력된다. 실제 외부 Archive에서는 경로 및 심볼릭 링크, 압축 해제 크기, 덮어쓰기 가능성을 확인한다.

### zcat — gzip 압축 내용을 표준 출력으로 전달 {#cmd-zcat}

파일을 디스크에 풀지 않고 내용을 다음 명령으로 전달한다. gzip -dc와 유사하다.

**예제**

```bash
printf 'A\nB\n' | gzip > demo.gz; zcat demo.gz | wc -l
```

2가 출력된다. 원본 압축 파일은 변경되지 않는다.

**동작 원리와 활용**

gzip 압축 파일을 해제된 스트림으로 읽는다. 중간 파일을 생성하지 않고 grep이나 wc에 전달할 수 있다.

```bash
printf 'A\nB\n' | gzip | zcat | wc -l
```

2가 출력된다.

### gunzip — gzip 압축 해제 {#cmd-gunzip}

gzip -d와 같은 역할이다. -c를 사용하면 표준 출력으로 전달하고 원본을 유지한다.

**예제**

```bash
gunzip -c demo.gz
```

앞 예제에서 생성한 A와 B가 출력된다. -c 없는 해제는 원본 압축 파일을 제거할 수 있다.

**동작 원리와 활용**

기본 동작은 압축 파일을 해제하면서 원본 압축 파일을 제거할 수 있다. `-c`는 표준 출력으로 보내므로 원본을 보존하는 데 유용하다.

```bash
printf 'RNA01\n' | gzip | gunzip -c
```

RNA01이 출력된다.

