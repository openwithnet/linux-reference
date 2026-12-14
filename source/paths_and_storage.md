## 파일 식별 및 경로 처리

파일 이름은 내용의 형식을 보장하지 않는다. `file`은 내용과 형식의 특징을 조사하고 `stat`은 파일의 metadata를 조회한다. 경로의 구성 요소를 문자열로 분리하는 작업과 실제 파일시스템에서 경로를 해석하는 작업 역시 구별해야 한다.

| 명령어 | 관찰 대상 | 선택 기준 |
|---|---|---|
| `ls -l` | 파일 목록 및 속성 | 여러 파일을 빠르게 조사 |
| `stat` | 개별 파일의 metadata | 시간, Inode, 권한 등 정밀 조사 |
| `file` | 내용의 형식 | 확장자를 신뢰할 수 없는 경우 |
| `basename` | 경로의 마지막 요소 | 파일명 또는 접미사 추출 |
| `dirname` | 마지막 요소 앞의 경로 | 상위 경로 문자열 추출 |
| `realpath` | 정규화된 경로 | 실제 위치 및 절대 경로 확인 |
| `readlink` | Symbolic Link의 대상 | 링크가 가리키는 문자열 확인 |

### file — 파일 형식 조사 {#cmd-file}

`file`은 파일시스템의 속성과 파일 내부의 특징(magic number 등)을 조사하여 형식을 추정한다. 확장자만으로 판단하지 않으며, 형식이 유효하거나 파일 전체가 손상되지 않았음을 보증하지는 않는다.

**사용 형식**

`file [OPTIONS] FILE...`

| 옵션 | 설명 |
|---|---|
| `-b` | 출력에서 파일명 생략 |
| `--mime-type` | MIME 형식 표시 |
| `-L` | Symbolic Link의 대상 조사 |

**예제**

```bash
printf 'sample\tvalue\nA\t12\n' > data.tsv
file data.tsv
file --mime-type -b data.tsv
```

두 번째 조회는 일반적으로 `text/plain`을 반환한다. TSV의 열 구조까지 검사하는 것은 아니므로 별도의 parser로 검증해야 한다. 관련 명령어는 `stat`, `od`, `head`이다. 공식 매뉴얼은 `man file`로 확인한다.

### basename — 경로에서 마지막 요소 추출 {#cmd-basename}

경로를 문자열로 취급하며 파일의 존재 여부를 검사하지 않는다. 파일명에서 확장자를 제거하여 결과 파일의 이름을 만드는 데 유용하다.

`basename NAME [SUFFIX]`

```bash
basename /data/run/sample.fastq.gz
basename /data/run/sample.fastq.gz .fastq.gz
```

결과는 각각 `sample.fastq.gz`, `sample`이다. GNU 구현의 `-s SUFFIX`는 접미사를 지정하고 `-a`는 여러 이름을 처리한다. 확장자를 제거한다고 실제 파일 이름이 변경되는 것은 아니다. 관련 명령어: `dirname`, `realpath`. 공식 자료: GNU Coreutils manual.

### dirname — 경로에서 디렉터리 부분 추출 {#cmd-dirname}

마지막 경로 요소를 제거한 문자열을 반환한다. 입력 경로가 실제 디렉터리를 가리키는지 검사하지 않는다.

`dirname NAME...` (GNU)

```bash
dirname /data/run/sample.tsv
dirname sample.tsv
```

결과는 각각 `/data/run`, `.`이다. `dirname`으로 얻은 경로를 `mkdir -p`에 전달하면 필요한 출력 디렉터리를 만들 수 있다. 변수로 전달할 때는 따옴표로 감싼다. GNU `-z`는 NUL 종료 출력을 사용한다. 공식 자료: GNU Coreutils manual.

### realpath — 경로 정규화 및 절대 경로 확인 {#cmd-realpath}

`realpath`는 상대 경로, `.` 및 `..`, Symbolic Link 등을 해석하여 정규화된 경로를 출력한다. 문자열 조작만 수행하는 `basename`, `dirname`과 달리 파일시스템에 의존한다.

`realpath [OPTIONS] FILE...`

| 옵션 | 의미 |
|---|---|
| `-e` | 모든 구성 요소가 존재해야 함 |
| `-m` | 존재하지 않는 구성 요소 허용 |
| `--relative-to=DIR` | 지정 디렉터리 기준 상대 경로 출력 |

```bash
mkdir -p run/results
realpath -e run/results
realpath --relative-to="$PWD" run/results
```

첫 번째 결과는 현재 실습 위치에 따라 달라지고 두 번째는 `run/results`이다. 경로 정규화 결과가 이후에도 동일하다는 보장은 없다. 다른 프로세스가 링크나 디렉터리를 변경할 수 있기 때문이다. 공식 자료: GNU Coreutils manual.

### readlink — Symbolic Link 대상 확인 {#cmd-readlink}

기본 사용법은 Symbolic Link에 저장된 대상 경로 문자열을 출력한다. 대상이 상대 경로라면 그대로 출력한다. `-f`를 지정하면 경로 정규화를 수행하는 GNU 기능을 이용한다.

`readlink [OPTIONS] FILE...`

```bash
printf 'result\n' > result.txt
ln -s result.txt latest.txt
readlink latest.txt
readlink -f latest.txt
```

첫 번째 결과는 `result.txt`이며 두 번째는 실제 절대 경로이다. 일반 파일에 기본 `readlink`를 실행하면 성공하지 않는다. 링크의 존재와 링크 대상의 존재는 별개이다. `realpath -e`로 모든 구성 요소의 존재를 확인할 수 있다. 공식 자료: GNU Coreutils manual.

## 파일 탐색 — 색인과 직접 탐색

`find`는 지정한 디렉터리 트리를 조사하고 조건과 동작을 결합한다. `locate`는 기존 색인을 검색하므로 빠르지만 갱신 이후 생성된 파일이 누락되거나 이미 삭제된 파일이 표시될 수 있다. `fd`는 직접 탐색을 간결하게 표현하는 도구이다. 기본적으로 숨김 파일 및 무시 규칙에 해당하는 파일을 제외할 수 있어 `find`와 결과가 다르다.

| 항목 | `find` | `locate` | `fd` |
|---|---|---|---|
| 탐색 대상 | 현재 파일시스템 | 파일명 색인 | 현재 파일시스템 |
| 조건 | 크기, 시간, 권한, 유형 등 | 경로 패턴 | 이름, 확장자, 유형 등 |
| 기본 검색 범위 | 지정한 시작 경로 | 구성된 색인 범위 | 지정한 경로 및 기본 제외 규칙 |
| 선택 기준 | 정교한 조건과 후속 동작 | 빠른 위치 확인 | 일상적인 개발 작업 |

### locate — 색인을 이용한 파일 검색 {#cmd-locate}

Ubuntu에서 `plocate` 패키지로 제공되는 구현을 사용할 수 있다. 실행 파일 및 옵션은 설치 환경에 따라 확인한다. 데이터베이스 갱신은 `updatedb` 또는 배포판의 예약 작업이 담당한다. 전체 시스템의 색인을 검색할 수 있으므로 현재 디렉터리만 검색하는 `find .`과 범위가 같지 않다.

```bash
locate '*.csv'
```

색인에 기록된 CSV 경로를 출력한다. `-i`는 대소문자 무시, `-e`는 존재하는 항목만 출력하는 옵션이다(plocate 기준). 접근 권한과 제외 경로 설정도 결과에 영향을 준다. 설치되지 않은 환경에서는 `man locate` 대신 패키지 문서를 확인한다. 이 예제는 색인 환경 확보 후 검증할 예정이다.

### fd — 간결한 파일 탐색 {#cmd-fd}

`fd`는 기본적으로 정규표현식 기반의 이름 검색을 제공하며 확장자, 파일 유형 등의 필터를 쉽게 적용한다. Ubuntu의 `fd-find` 패키지는 실행 파일 이름이 `fdfind`일 수 있다.

```bash
fdfind -t f -e csv .
fdfind -H -I -t f -e csv .
```

`-t f`는 일반 파일, `-e csv`는 확장자, `-H`는 숨김 항목 포함, `-I`는 무시 규칙 비적용이다. 결과가 `find . -type f -name '*.csv'`와 정확히 같다고 가정하지 않는다. 대소문자, 링크 처리 등의 차이가 있기 때문이다. 공식 프로젝트: https://github.com/sharkdp/fd. 설치 환경 검증은 별도 수행한다.

## 파일 비교 및 변경 사항 적용

비교는 파일의 동일성 확인부터 변경된 행의 분석, 두 데이터 집합의 공통 원소 탐색에 이르기까지 서로 다른 목적을 포함한다.

| 명령어 | 비교 단위 | 주요 용도 |
|---|---|---|
| `cmp` | 바이트 | 파일 내용의 동일성 |
| `diff` | 주로 텍스트 행 | 수정 사항 확인 |
| `comm` | 정렬된 행 | 두 목록의 공통 및 차집합 |
| `patch` | 변경 기록 | diff 형식의 변경 사항 적용 |

공통 실습 데이터는 다음과 같이 생성한다.

```bash
printf 'A\nB\nC\n' > old.txt
printf 'A\nB\nD\n' > new.txt
```

### cmp — 바이트 단위 비교 {#cmd-cmp}

`cmp FILE1 FILE2`는 첫 번째 차이의 위치를 표시한다. `-s`는 출력 없이 종료 상태만 반환하며 `-l`은 서로 다른 바이트를 보고한다. 동일한 파일은 종료 상태 0, 차이가 있으면 1, 실행 오류는 2(GNU 기준)이다.

```bash
cmp old.txt new.txt
cmp -s old.txt old.txt; printf '%s\n' "$?"
```

두 번째 결과는 0이다. 큰 바이너리 데이터의 복사 여부 검사에서 직접 비교가 유용하며 해시 기반 무결성 기록과 목적이 다르다. 공식 자료: GNU Diffutils manual.

### diff — 텍스트 변경 사항 비교 {#cmd-diff}

`diff`는 행 단위로 변경된 내용을 표시한다. `-u`는 통합 형식(unified diff), `-r`은 디렉터리 재귀 비교, `-q`는 차이 존재 여부만 보고한다. 파일 내용이 다르면 종료 상태 1이며 일반적인 실행 실패와 구분해야 한다.

```bash
diff -u old.txt new.txt
```

출력의 일부는 다음과 같다(헤더 및 시간 생략).

```text
@@ -1,3 +1,3 @@
 A
 B
-C
+D
```

앞의 `-`는 삭제된 행, `+`는 추가된 행이다. 공백으로 시작하는 행은 변경 주변의 문맥이다. 공식 자료: https://www.gnu.org/software/diffutils/manual/.

### comm — 정렬된 두 목록의 공통 및 차이 확인 {#cmd-comm}

`comm`은 같은 정렬 규칙으로 정렬된 두 파일을 비교한다. 기본 출력은 첫 파일에만 존재하는 행, 두 번째에만 존재하는 행, 공통 행의 세 열이다. `-1`, `-2`, `-3`은 각각 해당 열을 숨긴다.

```bash
LC_ALL=C sort -u old.txt > old.sorted
LC_ALL=C sort -u new.txt > new.sorted
LC_ALL=C comm -12 old.sorted new.sorted
LC_ALL=C comm -23 old.sorted new.sorted
```

첫 번째 `comm`은 A와 B, 두 번째는 C를 출력한다. 유전자 ID 집합을 비교할 때 적합하다. 중복의 의미를 유지해야 하는 데이터에는 `sort -u`를 무조건 적용하지 않는다. 공식 자료: GNU Coreutils manual.

### patch — 변경 기록을 파일에 적용 {#cmd-patch}

`patch`는 diff 기록을 이용하여 기존 파일을 수정한다. `--dry-run`으로 변경 가능 여부를 미리 확인할 수 있으며 `-R`은 역방향 적용을 의미한다. 경로를 제거하는 `-pN` 옵션은 패치 헤더의 경로 구조에 따라 선택한다.

```bash
diff -u old.txt new.txt > change.diff
cp old.txt trial.txt
patch --dry-run trial.txt < change.diff
patch trial.txt < change.diff
cmp trial.txt new.txt
```

`diff`의 종료 상태 1은 이 예제에서 정상적인 차이 검출이다. 마지막 `cmp`가 성공하면 내용은 동일하다. 출처가 불분명한 패치를 실제 연구 소스에 적용하지 말고 별도 복사본에서 검토한다. 공식 자료: GNU Diffutils manual의 patch 설명 및 `man patch`.

## 저장 공간과 장치 조회

저장 공간이 부족하다는 문제는 서로 다른 층에서 관찰해야 한다. `lsblk`는 장치, `findmnt`는 마운트 관계, `df`는 파일시스템의 공간, `du`는 접근 가능한 파일 및 디렉터리가 사용하는 공간을 조사한다. 삭제된 파일이 프로세스에 의해 열린 상태라면 `du`에는 나타나지 않더라도 `df`에는 사용 공간이 남아 있을 수 있다.

| 명령어 | 질문 | 관찰 대상 |
|---|---|---|
| `lsblk` | 어떤 블록 장치가 있는가? | 장치 및 파티션 |
| `findmnt` | 어떤 파일시스템이 어디에 연결되었는가? | 마운트 관계 |
| `df` | 얼마나 남았는가? | 파일시스템 |
| `du` | 어디에서 공간을 쓰는가? | 파일 및 디렉터리 |

### df — 파일시스템 공간 조회 {#cmd-df}

`df [OPTIONS] [FILE...]`는 파일을 포함하는 마운트된 파일시스템의 전체 및 사용 가능 공간을 표시한다. `-h`는 사람이 읽기 쉬운 크기, `-T`는 파일시스템 유형, `-i`는 Inode 사용량을 표시한다.

```bash
df -h .
df -i .
```

출력은 환경에 따라 달라진다. 디스크에 공간이 남아도 Inode가 소진되면 새 파일 생성이 실패할 수 있다. 파일시스템에 따라 Inode 통계의 의미와 제공 여부가 달라진다. 공식 자료: GNU Coreutils manual.

### du — 파일 및 디렉터리 공간 사용량 조회 {#cmd-du}

`du [OPTIONS] [FILE...]`는 디렉터리 트리를 조사하여 저장 공간 사용량을 집계한다. `-s`는 합계, `-h`는 읽기 쉬운 단위, `--max-depth=1`은 표시 깊이 제한, `--apparent-size`는 논리적 파일 크기 기준이다.

```bash
du -sh .
du -h --max-depth=1 . | sort -h
```

희소 파일, Hard Link 및 압축 파일시스템 등은 표시 값과 실제 물리적 사용량의 관계에 영향을 준다. 접근 권한이 부족하면 집계가 불완전할 수 있다. GNU `sort -h`와 조합할 수 있다. 공식 자료: GNU Coreutils manual.

### lsblk — 블록 장치 구조 조회 {#cmd-lsblk}

블록 장치와 파티션의 관계를 조사하는 util-linux 도구이다. `-f`는 파일시스템 정보, `-o`는 출력 열, `-J`는 JSON 출력이다. 기본 열은 버전에 따라 변경될 수 있어 자동화에서는 명시적으로 열을 선택한다.

```bash
lsblk -o NAME,TYPE,SIZE,MOUNTPOINTS
```

출력은 하드웨어 및 컨테이너 환경에 따라 다르다. 장치 목록을 확인하는 것 자체는 포맷하거나 파티션을 변경하지 않는다. 공식 자료: `man lsblk`.

### findmnt — 마운트 관계 확인 {#cmd-findmnt}

`findmnt`는 마운트된 파일시스템을 조회한다. `-T PATH`는 해당 경로가 속한 마운트를 조사하며 `-o`는 출력 열을 지정한다. `-J`는 JSON 출력이다.

```bash
findmnt -T . -o TARGET,SOURCE,FSTYPE
```

현재 작업 경로가 속한 파일시스템의 대상, 원본 및 유형을 보여준다. 컨테이너에서 `SOURCE`가 overlay 등으로 나타날 수 있다. 공식 자료: `man findmnt`.

**실무 활용 — 저장 공간 부족 진단**

먼저 `df -h .`로 공간 부족 여부를 확인하고 `findmnt -T .`로 조사 대상 마운트를 식별한다. 해당 위치에서 `du -h --max-depth=1 . | sort -h`로 사용량이 큰 하위 영역을 좁힌다. 두 결과가 다르면 열린 삭제 파일, 다른 마운트, 접근 권한 등을 조사한다. 삭제는 원인과 데이터 보존 요구를 확인한 다음 수행한다.


## 장치와 파일시스템의 연결

장치 목록을 확인하는 것과 파일시스템을 경로에 연결하는 것은 다르다. 실제 장치 변경은 실습 VM에서만 수행한다.

| 명령어 | 역할 |
|---|---|
| `mount` | 파일시스템 연결 및 조회 |
| `umount` | 파일시스템 연결 해제 |
| `blkid` | 블록 장치의 식별 정보 조회 |
| `fdisk` | 파티션 테이블 조사 |
| `parted` | 파티션 구조 조회 및 관리 |
| `sync` | 캐시된 쓰기 데이터의 동기화 |
| `dd` | 바이트 단위 데이터 복사 |

### mount — 파일시스템 연결 및 조회 {#cmd-mount}

장치의 파일시스템을 디렉터리에 연결한다. 인수 없이 실행하면 기존 연결 정보를 표시한다. -t는 파일시스템 유형, -o는 연결 옵션을 지정한다.

**예제**

```bash
mount
```

현재 연결 목록을 확인한다. 새 연결이나 remount는 관리자 권한 및 장치 확인이 필요하다. findmnt의 구조화된 출력이 조회에 더 편리하다.

**마운트 상태 읽기**

장치 이름만으로 파일 접근 경로를 알 수 없다. 마운트 관계를 확인하여 어느 파일시스템에 기록되는지 파악한다.

```bash
findmnt --target . -o TARGET,SOURCE,FSTYPE,OPTIONS
```

현재 경로를 포함하는 마운트의 대상, 원본 및 옵션을 확인한다. 이 조회는 새로운 장치 연결을 수행하지 않는다. mount로 실제 연결을 변경하려면 권한과 장치 확인이 필요하다.

### umount — 파일시스템 연결 해제 {#cmd-umount}

연결된 파일시스템을 경로에서 분리한다. 열린 파일이나 현재 작업 디렉터리가 있으면 busy 오류가 발생할 수 있다.

**예제**

```bash
umount --help
```

실습에서는 사용 형식만 확인한다. 실제 연결 해제 전 작업 종료와 데이터 저장을 확인한다. 강제 해제는 일반 해결책이 아니다.

**동작 원리와 활용**

파일시스템을 경로에서 분리한다. 사용 중인 파일이나 현재 작업 디렉터리가 있으면 실패할 수 있다. 강제 분리보다 사용 중인 프로세스를 먼저 확인한다.

```bash
findmnt --target .
# 관리자가 확인한 별도 실습 마운트에 한해: umount /mnt/demo
```

첫 명령은 현재 경로의 마운트를 조회한다. 두 번째는 실행하지 않는 형식 예시이다.

### blkid — 블록 장치의 식별 정보 조회 {#cmd-blkid}

파일시스템 UUID, LABEL, TYPE 등의 서명을 조회한다. lsblk와 달리 블록 장치의 서명에 초점을 둔다.

**예제**

```bash
blkid -o value -s UUID /dev/sdb1
```

예시 장치의 UUID를 조회한다. 장치명은 실제 lsblk 결과에 맞추며 권한에 따라 조회 결과가 다를 수 있다.

**파일시스템 식별자**

UUID와 LABEL은 파일시스템 식별에 이용된다. 장치 이름이 부팅 또는 연결 순서에 따라 달라질 수 있기 때문이다.

```bash
lsblk -o NAME,FSTYPE,LABEL,UUID
blkid
```

blkid는 권한 및 캐시 상태에 따라 정보가 제한될 수 있다. UUID가 있다고 해서 내용의 무결성이 증명되지는 않는다.

### fdisk — 파티션 테이블 조사 {#cmd-fdisk}

디스크를 논리적으로 나누는 파티션 테이블을 조사하거나 편집한다. -l은 목록 조회 모드이다.

**예제**

```bash
fdisk --help
```

사용 형식을 확인한다. 실제 디스크의 파티션 변경은 데이터 손실 위험이 있으므로 예제에서는 수행하지 않는다.

**동작 원리와 활용**

파티션 테이블을 조사하거나 변경한다. 조회와 편집을 엄격히 구분한다. 다음은 실제 장치 대신 임시 이미지의 파티션 정보를 읽는 예제이다.

```bash
scratch=$(mktemp)
truncate -s 16M "$scratch"
fdisk -l "$scratch"
rm -- "$scratch"
```

빈 이미지의 크기 등이 표시될 수 있다. 파티션 생성은 수행하지 않는다.

### parted — 파티션 구조 조회 및 관리 {#cmd-parted}

GPT 등의 파티션 테이블을 다룬다. print는 조회 동작이며 일부 편집 명령은 즉시 반영된다.

**예제**

```bash
parted --help
```

옵션을 조사한다. 실제 장치에 대한 편집은 전용 VM과 백업이 확보된 경우에만 수행한다.

**동작 원리와 활용**

파티션 테이블을 조사하거나 관리한다. `print`는 조회이며 `mklabel`, `mkpart`는 상태를 변경한다. 실제 디스크에는 실습하지 않는다.

```bash
scratch=$(mktemp)
truncate -s 16M "$scratch"
parted -s "$scratch" print
rm -- "$scratch"
```

빈 이미지에서는 인식 가능한 파티션 테이블이 없다는 메시지가 나타날 수 있다.

### sync — 캐시된 쓰기 데이터의 동기화 {#cmd-sync}

커널에 남아 있는 쓰기 데이터를 저장장치로 반영하도록 요청한다. 일반적인 파일 복제 도구와 달리 파일 내용을 새 경로에 복사하지 않는다.

**예제**

```bash
sync --help
```

동기화의 범위를 확인한다. 동기화 자체는 응용프로그램의 데이터 일관성이나 백업을 보장하지 않는다.

**동작 원리와 활용**

Kernel이 지연 처리하는 쓰기 데이터를 저장장치로 전달하도록 요청한다. 파일시스템을 안전하게 분리하는 작업 자체를 대체하지 않는다. GNU 구현의 파일 인수는 지정 파일의 동기화에 사용된다.

```bash
scratch=$(mktemp)
printf 'sample\n' > "$scratch"
sync "$scratch"
rm -- "$scratch"
```

정상 실행 시 보통 출력은 없다. 임시 파일만 사용한다.

### dd — 바이트 단위 데이터 복사 {#cmd-dd}

입력과 출력의 블록 단위 복사에 사용한다. if와 of는 입력과 출력, bs는 블록 크기, count는 입력 블록 수를 지정한다.

**예제**

```bash
printf ABCDEF > input.bin; dd if=input.bin of=copy.bin bs=1 count=3 status=none; cat copy.bin
```

ABC가 출력된다. of를 실제 장치로 지정하면 데이터를 덮어쓸 수 있으므로 예제는 임시 일반 파일만 사용한다.
