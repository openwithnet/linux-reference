## 파일 생성, 복사, 이동 및 삭제

파일에 대한 조작은 이름의 변경, 데이터의 복제, 디렉터리 항목의 제거, 메타데이터 변경이라는 서로 다른 동작을 포함한다. 파일명이 파일의 실체와 동일한 것은 아니다. 같은 inode를 가리키는 hard link가 여러 개 존재할 수 있으며, 파일이 열린 상태에서는 마지막 디렉터리 항목을 제거한 뒤에도 데이터가 즉시 해제되지 않을 수 있다.

| Operation | Command | 주된 변경 대상 |
|---|---|---|
| Create or update timestamps | `touch` | 파일 또는 시간 정보 |
| Copy | `cp` | 대상 파일의 데이터와 선택된 속성 |
| Rename or move | `mv` | 디렉터리 항목 또는 파일 복사 후 제거 |
| Remove | `rm` | 디렉터리 항목 |
| Create directory | `mkdir` | 디렉터리 구조 |
| Remove empty directory | `rmdir` | 빈 디렉터리 |
| Inspect metadata | `stat` | 조회 전용 |
| Create links | `ln` | 이름과 inode 또는 대상 경로의 관계 |

### touch — 파일 생성 및 시간 정보 변경 {#cmd-touch}

`touch` — GNU Coreutils.

파일의 접근 시간(atime)과 수정 시간(mtime)을 변경한다. 기본적으로 존재하지 않는 파일은 빈 파일로 생성한다.

mtime은 내용 수정 시각, atime은 접근 시각, ctime은 inode 상태 변경 시각이다. ctime은 생성 시각이 아니다. 파일시스템에 따라 별도의 birth time을 제공할 수 있다. touch로 기존 파일의 시간을 변경해도 내용은 지워지지 않는다. 커널의 atime 갱신 정책은 실제 접근 시각 기록에 영향을 준다.

**사용 형식**

`touch [OPTION]... FILE...`

**예제**

`touch notes.txt`는 파일이 없으면 생성한다. 이미 존재하면 내용을 유지하면서 시간을 갱신한다.

**주요 옵션 및 Expression**

`-a`: 접근 시간만 변경. `-m`: 수정 시간만 변경. `-c`: 없는 파일을 생성하지 않음. `-r REF`: 기준 파일의 시간을 사용. `-d STRING`: 지정 시각 사용(GNU). `-t STAMP`: 숫자 형식 시각 지정.

**실무 활용**

`touch -d '2026-01-01 00:00:00 UTC' marker`로 시간 기준 파일을 만든다. 이어서 `find data -type f -newer marker`로 기준보다 mtime이 새로운 파일을 찾는다.

**다른 명령어와의 조합**

`touch -r original.txt copy.txt`로 접근 및 수정 시간을 맞춘 후 `stat`으로 비교한다. 시간 일치는 내용 일치를 보장하지 않는다.

**흔히 발생하는 오류**

파일 생성 시각을 바꾸는 도구로 오해하기 쉽다. `touch -c missing`은 파일을 생성하지 않으면서 성공할 수 있으므로 성공 코드만으로 존재를 판단하지 않는다.

**주의사항**

원본 연구 데이터의 타임스탬프는 provenance의 일부일 수 있다. 원본이 아니라 복사본 또는 합성 데이터에서 실습한다.

**구현 및 호환성**

GNU `-d`는 POSIX 이식성을 가정하지 않는다. 시간대와 파일시스템의 시간 해상도를 기록한다.

**관련 명령어**

`stat`, `find`, `date`, `test`.

**공식 참고자료**

https://www.gnu.org/software/coreutils/manual/

### cp — 파일 및 디렉터리 복사 {#cmd-cp}

`cp` — copy files and directories (GNU Coreutils).

파일 또는 디렉터리의 복사본을 생성한다.

일반적인 복사에서는 대상이 별도 inode를 갖는다. 기존 대상 파일에 덮어쓰는 경우에는 대상 inode가 유지될 수 있다. 데이터 복사와 권한, 소유권, 타임스탬프, 링크 구조 등의 속성 보존은 별개의 문제이다. 디렉터리 전체를 복제할 때는 재귀 복사가 필요하다. 심볼릭 링크의 역참조 여부는 옵션과 호출 방식에 따라 달라진다.

**사용 형식**

`cp [OPTION]... SOURCE DEST` 또는 `cp [OPTION]... SOURCE... DIRECTORY`.

**예제**

```bash
cp -- 'sample A.tsv' copy.tsv
cmp -- 'sample A.tsv' copy.tsv
```

`--`는 옵션의 종료를 나타낸다. 공백을 포함한 이름은 하나의 인수로 전달하도록 인용한다. cmp의 종료 상태 0은 내용이 일치함을 나타낸다.

**주요 옵션 및 Expression**

`-R`: 재귀 복사. `-a`: GNU archive 모드, 재귀 및 가능한 속성 보존. `-p`: mode, ownership, timestamps 보존 시도. `-i`: 덮어쓰기 전 확인. `-v`: 처리 내역 출력. `-P`: 원본 심볼릭 링크를 역참조하지 않음. `-L`: 원본 심볼릭 링크 역참조. `--reflink=auto`: 지원되는 파일시스템에서 copy-on-write 복사를 시도한다.

**실무 활용**

`cp -a data backup`은 backup이 존재하지 않을 때 data의 복사본을 backup이라는 이름으로 생성한다. backup이 이미 디렉터리라면 보통 그 내부에 data를 복사한다. `cp -a data/. backup/`은 data 자체가 아니라 내부 항목을 backup에 복사한다. 숨김 파일도 포함된다.

**다른 명령어와의 조합**

복사 전 `df -h .`로 대상 파일시스템 공간을 조사하고 복사 후 `cmp` 또는 `sha256sum`으로 파일 내용을 검증한다. 전체 디렉터리의 무결성은 상대 경로 기준 manifest를 비교하는 방법으로 검사할 수 있다.

**흔히 발생하는 오류**

재귀 복사를 백업과 동일시하면 안 된다. 실행 중인 프로그램이 데이터를 수정하면 일관되지 않은 시점의 복사본이 만들어질 수 있다. `-a`도 모든 환경에서 모든 속성을 완벽하게 보존한다고 가정하지 않는다. 권한 및 파일시스템 지원을 확인한다.

**주의사항**

기존 대상 덮어쓰기에 주의한다. `-i`는 대화형 작업에 유용하지만 무인 배치 작업에서는 입력 대기 문제가 생길 수 있다. 자동화에서는 충돌 정책을 명시하고 별도 출력 디렉터리를 사용하는 것이 좋다.

**구현 및 호환성**

`-R`과 `-p`는 널리 지원되지만 GNU `-a`, `--reflink`의 의미와 지원은 구현별로 확인한다.

**관련 명령어**

`mv`, `rsync`, `install`, `cmp`, `stat`, `sha256sum`.

**공식 참고자료**

https://www.gnu.org/software/coreutils/manual/

### mv — 파일 이동 및 이름 변경 {#cmd-mv}

`mv` — move or rename files.

파일이나 디렉터리의 이름 또는 위치를 변경한다.

동일 파일시스템 내에서는 보통 rename 계열 연산을 이용한다. 다른 파일시스템으로 이동할 때는 복사 후 원본 제거가 필요할 수 있다. 따라서 항상 원자적(atomic) 동작이라고 가정하면 안 된다. 원자적 이름 교체와 저장장치에 대한 내구성(durability)은 서로 다른 성질이다.

**사용 형식**

`mv [OPTION]... SOURCE DEST` 또는 `mv [OPTION]... SOURCE... DIRECTORY`.

**예제**

`mv -- draft.tsv final.tsv`로 이름을 변경한다. `mv -- final.tsv results/`로 기존 results 디렉터리 내부로 이동한다.

**주요 옵션 및 Expression**

`-i`: 덮어쓰기 확인. `-n`: 기존 대상 덮어쓰기 방지. `-v`: 진행 내용 표시. `-T`: 대상 경로를 일반 파일처럼 취급하여 디렉터리 내부 이동 해석을 방지(GNU).

**실무 활용**

분석 프로그램은 임시 결과를 완성한 후 같은 파일시스템에 있는 최종 경로로 이름을 변경할 수 있다. 독자는 불완전한 출력 파일을 읽을 위험을 줄일 수 있지만, 여러 파일을 하나의 트랜잭션으로 바꾸는 것은 아니다.

**다른 명령어와의 조합**

`cmp input.tsv staged.tsv && mv -- staged.tsv published.tsv`는 내용 비교가 성공한 경우에만 이동한다. 기존 published.tsv 덮어쓰기 정책은 별도 결정한다.

**흔히 발생하는 오류**

대상이 이미 디렉터리인지 여부에 따라 결과 경로가 달라진다. `-n`으로 건너뛴 작업의 종료 상태는 구현과 버전에 따라 확인해야 한다.

**주의사항**

이동 전에 원본과 대상 경로를 확인한다. 다른 파일시스템 간 이동에는 충분한 공간과 시간이 필요하며 실패 시 부분적인 결과가 남을 수 있다.

**구현 및 호환성**

GNU `-T`는 POSIX 공통 옵션이 아니다.

**관련 명령어**

`cp`, `rm`, `rename`, `stat`, `findmnt`.

**공식 참고자료**

https://www.gnu.org/software/coreutils/manual/

### rm — 파일 및 디렉터리 삭제 {#cmd-rm}

`rm` — remove files or directories.

지정 경로의 디렉터리 항목을 제거한다. 일반적인 휴지통 이동과 다르다.

파일 삭제는 보통 unlink 연산이다. hard link가 남아 있거나 열린 파일을 참조하는 프로세스가 있으면 데이터가 유지될 수 있다. 심볼릭 링크를 대상으로 삭제하면 일반적으로 링크 자체가 제거된다. 파일 삭제 권한은 해당 파일 자체의 쓰기 권한뿐 아니라 부모 디렉터리의 쓰기 및 탐색 권한, sticky bit 등의 영향을 받는다.

**사용 형식**

`rm [OPTION]... FILE...`

**예제**

아래 실습은 새 임시 디렉터리 안에서만 수행한다.

```bash
work=$(mktemp -d) || exit 1
touch "$work/disposable.txt"
rm -- "$work/disposable.txt"
rmdir -- "$work"
```

**주요 옵션 및 Expression**

`-i`: 항목별 확인. `-I`: 많은 파일 또는 재귀 삭제 시 한 번 확인(GNU). `-r`: 재귀 삭제. `-f`: 없는 파일 등을 무시하고 확인하지 않음. `-v`: 처리 내역 표시.

**실무 활용**

분석 프로그램이 생성한 임시 파일 하나를 지정해 제거한다. 원본 데이터와 출력 디렉터리를 분리하면 삭제 범위를 명확히 할 수 있다.

**다른 명령어와의 조합**

`find results -type f -name '*.tmp' -print`로 제거 후보를 먼저 조사한다. 실제 제거 단계는 별도로 수행하며 조회와 삭제 사이에 파일이 변경될 수 있음을 고려한다.

**흔히 발생하는 오류**

인용하지 않은 변수는 단어 분리와 glob 확장을 유발할 수 있다. `rm -f`가 성공해도 파일이 실제로 존재했음을 의미하지 않는다. 삭제했다고 해서 저장장치의 데이터가 안전하게 소거되는 것은 아니다.

**주의사항**

관리자 권한, 재귀 삭제 및 강제 옵션을 습관적으로 결합하지 않는다. 실제 연구 데이터에서는 검토된 경로, 백업, 복구 가능성을 확보한다. 이 Reference의 자동 검증은 생성한 합성 파일만 제거한다.

**구현 및 호환성**

GNU의 `-I`, root 보호 관련 옵션은 구현별로 다르다.

**관련 명령어**

`unlink`, `rmdir`, `find`, `lsof`.

**공식 참고자료**

https://www.gnu.org/software/coreutils/manual/

## 디렉터리 관리

디렉터리는 이름을 조직하는 구조이다. `mkdir`는 새로운 작업 공간을 만들고 `rmdir`는 빈 디렉터리만 제거한다. `rm -r`는 내부 항목도 제거하므로 목적과 위험성이 다르다.

### mkdir — 디렉터리 생성 {#cmd-mkdir}

`mkdir` — make directories.

디렉터리를 생성한다.

디렉터리는 이름과 파일 객체를 연결하는 파일시스템 구조이다. 디렉터리의 execute 권한은 경로 탐색, read 권한은 이름 목록 조회, write 권한은 항목 변경과 관련된다. 실제 권한은 umask와 ACL의 영향을 받을 수 있다.

**사용 형식**

`mkdir [OPTION]... DIRECTORY...`

**예제**

`mkdir -p project/data project/results project/logs`로 작업 구조를 준비한다.

**주요 옵션 및 Expression**

`-p`: 필요한 부모 디렉터리 생성, 이미 존재하는 디렉터리 허용. `-m MODE`: 지정 권한으로 생성. `-v`: 생성 경로 출력.

**실무 활용**

`mkdir -p "runs/$run_id/logs"`로 각 실험의 결과와 로그를 구분한다. run_id가 안전한 단일 경로 구성요소인지 검증한다.

**다른 명령어와의 조합**

`mkdir -p results && printf '%s\n' ready > results/status.txt`는 생성 성공 이후 파일을 기록한다.

**흔히 발생하는 오류**

`-p`가 기존 디렉터리의 권한을 수정하는 것은 아니다. 부모 경로에 일반 파일이 존재하면 실패한다.

**주의사항**

공유 연구 서버에서 쓰기 권한을 불필요하게 넓히지 않는다.

**구현 및 호환성**

`-p`, `-m`은 POSIX에 포함되며 GNU `-v`는 이식성을 확인한다.

**관련 명령어**

`rmdir`, `umask`, `chmod`, `mktemp`.

**공식 참고자료**

https://www.gnu.org/software/coreutils/manual/

### rmdir — 빈 디렉터리 삭제 {#cmd-rmdir}

`rmdir` — remove empty directories.

비어 있는 디렉터리만 제거한다.

파일 또는 하위 디렉터리가 존재하면 삭제가 실패한다. 숨김 파일도 디렉터리의 항목이다. 빈 디렉터리만 제거한다는 제약은 데이터 정리 작업에서 유용하다.

**사용 형식**

`rmdir [OPTION]... DIRECTORY...`

**예제**

`mkdir empty_dir && rmdir empty_dir`.

**주요 옵션 및 Expression**

`-p`: 빈 부모 디렉터리까지 순차적으로 제거. `-v`: 처리 내용 출력(GNU).

**실무 활용**

결과 파일이 존재하지 않는 빈 임시 디렉터리만 제거한다. 실패한 경우 내부 항목을 먼저 조사한다.

**다른 명령어와의 조합**

`ls -la directory`로 숨김 파일을 포함한 내용을 조회한다. 조회 이후 내용이 바뀔 수 있으므로 rmdir의 성공 여부를 확인한다.

**흔히 발생하는 오류**

`-p`는 지정한 디렉터리만 제거하는 것이 아니다. 제거 가능한 부모까지 영향을 준다.

**주의사항**

빈 디렉터리도 프로젝트에서 의미 있는 구조일 수 있으므로 필요한 경로를 보존한다.

**구현 및 호환성**

POSIX `rmdir`과 GNU 확장 옵션을 구분한다.

**관련 명령어**

`mkdir`, `rm`, `find`.

**공식 참고자료**

https://www.gnu.org/software/coreutils/manual/

## 파일 속성과 링크

파일의 시간, 소유권, inode 및 링크 수는 파일 이름만으로 알 수 없다. `stat`은 이 메타데이터를 관찰하며 `ln`은 객체를 참조하는 이름을 추가한다. 복제와 참조를 구분해야 한다.

### stat — 파일 속성 조회 {#cmd-stat}

`stat` — display file or filesystem status.

파일의 유형, 크기, inode, 권한, 소유권, 시간 정보 등을 조회한다.

논리적 파일 크기와 실제 할당 블록은 같지 않을 수 있다. sparse file이 대표적인 예이다. inode 번호는 파일시스템 내에서 의미를 갖는다. 파일의 식별에는 장치 식별자와 inode 번호의 조합을 고려한다. ctime은 inode 상태 변경 시간이다.

**사용 형식**

`stat [OPTION]... FILE...`

**예제**

`stat sample.tsv` 및 `stat -c '%s %a %n' sample.tsv`.

**주요 옵션 및 Expression**

`-L`: 심볼릭 링크 역참조. `-c FORMAT`: 출력 형식 지정. `-f`: 파일 대신 파일시스템 상태 조회. GNU 형식 `%s`: byte 크기, `%i`: inode 번호, `%h`: hard link 수, `%a`: 숫자 권한, `%d`: 장치 번호, `%y`: mtime.

**실무 활용**

`stat -c '%d:%i %h %n' sample.tsv alias.tsv`로 두 이름의 장치와 inode 정보를 비교한다. 동일 파일 객체를 가리키는지 판단하는 데 도움이 된다.

**다른 명령어와의 조합**

`stat -c '%s' sample.tsv`와 `du -B1 sample.tsv`로 논리 크기와 할당 공간의 차이를 조사한다. 압축, 공유 블록 등 파일시스템의 특성에 따라 해석이 달라질 수 있다.

**흔히 발생하는 오류**

inode 번호가 같다는 이유만으로 서로 다른 파일시스템의 파일을 동일하게 판단하면 안 된다. 타임스탬프도 내용의 동일성을 보장하지 않는다.

**주의사항**

조회 전용이지만 경로, 소유자, 시간 정보 공개 시 민감한 정보가 포함될 수 있다.

**구현 및 호환성**

GNU stat의 `-c` 형식은 BSD 계열 stat과 다르다.

**관련 명령어**

`ls`, `file`, `ln`, `du`, `find`.

**공식 참고자료**

https://www.gnu.org/software/coreutils/manual/

### ln — 링크 생성 {#cmd-ln}

`ln` — make links between files.

기본적으로 hard link를 생성하며 `-s`를 사용하면 symbolic link를 생성한다.

Hard link는 같은 파일시스템의 동일 inode를 가리키는 새로운 디렉터리 항목이다. Symbolic link는 별도 파일 객체로서 대상 경로 문자열을 갖는다. 상대적인 심볼릭 링크의 대상은 링크가 위치한 디렉터리를 기준으로 해석한다. 일반적인 Linux 환경에서 디렉터리 hard link 생성은 제한되며 파일시스템을 가로질러 hard link를 만들 수 없다.

![Figure II-3. Hard links and symbolic links](assets/inodes.png){width=95%}

**사용 형식**

`ln [OPTION]... TARGET LINK_NAME`

**예제**

```bash
printf 'sample\n' > original.txt
ln original.txt hard.txt
ln -s original.txt sym.txt
stat -c '%d:%i %h %n' original.txt hard.txt
readlink sym.txt
```

original.txt와 hard.txt는 장치 및 inode가 동일하고 link count는 2이다. sym.txt는 별개의 링크이며 readlink는 저장된 대상 경로를 출력한다.

**주요 옵션 및 Expression**

`-s`: symbolic link. `-i`: 기존 대상 교체 전 확인. `-v`: 처리 내역 표시. `-T`: 대상 디렉터리 해석 방지(GNU).

**실무 활용**

`ln -s dataset-v2 current`로 버전별 데이터셋의 현재 선택을 표현할 수 있다. 기존 current의 교체 및 동시 접근은 별도 정책을 요구한다. 링크만 복사할 것인지 실제 데이터를 복사할 것인지 구분한다.

**다른 명령어와의 조합**

`ls -li`와 `stat`으로 hard link 관계를 조사하고 `readlink`와 `realpath`로 symbolic link의 대상 및 해석 경로를 조사한다.

**흔히 발생하는 오류**

hard link는 독립적인 백업이 아니다. 한 이름을 통해 파일 내용을 수정하면 다른 이름에서도 변경된 내용을 볼 수 있다. symbolic link는 대상이 삭제되면 dangling link가 될 수 있다. 대상이 존재하지 않아도 symbolic link 자체는 생성 가능하다.

**주의사항**

강제 링크 교체를 수행하기 전에 기존 대상이 일반 파일인지 링크인지 확인한다. 중요한 데이터의 보존을 hard link 하나에 의존하지 않는다.

**구현 및 호환성**

GNU 옵션 및 파일시스템별 링크 지원을 확인한다.

**관련 명령어**

`stat`, `ls`, `readlink`, `realpath`, `unlink`, `cp`.

**공식 참고자료**

https://www.gnu.org/software/coreutils/manual/

## 기술 해설 — 파일의 식별, 이름 및 저장

파일의 이름은 파일 객체에 대한 접근 경로이다. 예를 들어 original.txt와 hard.txt가 같은 inode를 가리킨다면 하나의 이름을 삭제해도 나머지 이름을 통해 접근할 수 있다. 그러나 symbolic link는 경로를 저장하기 때문에 original.txt를 삭제하면 hard.txt가 여전히 존재하더라도 sym.txt는 그 이름을 자동으로 찾아가지 못한다.

이 차이는 연구 데이터의 버전 관리, 백업 및 분석 결과 배포에서 중요하다. Hard link는 저장 공간을 절약할 수 있지만 독립적인 복사본이 아니다. Symbolic link는 버전 경로를 선택하는 데 유용하지만 대상 경로가 유지되어야 한다. 독립 복사본이 필요한 경우 cp를 사용하고 내용 검증을 수행한다.

| Property | Independent copy | Hard link | Symbolic link |
|---|---|---|---|
| File identity | 보통 별도 inode | 동일 inode | 별도 inode |
| Target modification | 독립적 | 동일 객체에 반영 | 대상 경로를 통해 접근 |
| Original name removed | 복사본 유지 | 남은 링크 유지 | 대상 경로가 없으면 dangling |
| Cross-filesystem | 가능 | 불가 | 가능 |
| Backup suitability | 검증과 일관성 확보 필요 | 독립 백업 아님 | 대상 데이터 자체를 보존하지 않음 |

## 실무 활용 — 연구 데이터 복사 및 검증

새로운 작업 디렉터리를 생성하고 원본을 복사한 뒤 내용 일치를 확인하는 과정이다. 실습용 합성 데이터에 적용한다.

```bash
work=$(mktemp -d) || exit 1
mkdir -p "$work/input" "$work/staging" || exit 1
printf 'id\tvalue\nA\t42\n' > "$work/input/sample.tsv"
cp -- "$work/input/sample.tsv" "$work/staging/sample.tsv" &&
    cmp -- "$work/input/sample.tsv" "$work/staging/sample.tsv" &&
    mv -- "$work/staging/sample.tsv" "$work/staging/verified.tsv"
```

이 과정은 파일의 내용이 복사 시점에 일치하는지 확인한다. 과학적 데이터의 의미, 스키마, 측정 품질 또는 분석의 타당성까지 검증하는 것은 아니다. 원본 데이터가 동시에 변경될 수 있는 시스템에서는 snapshot 또는 별도의 일관성 확보 절차가 필요하다. 실습이 끝난 후에는 work 경로를 확인하고 생성된 파일만 제거한다.

## Shell 해설 — Quoting과 Pipeline

Quoting은 Shell의 해석 단계에서 인수의 경계를 보존하는 방법이다. 작은따옴표는 내부의 문자들을 그대로 유지하고, 큰따옴표 안에서는 변수 및 명령 치환 등이 여전히 수행될 수 있다. 변수 값에 공백이 들어 있을 가능성이 있으면 `"$var"`로 인용하는 것이 일반적인 안전한 기본값이다. `"$@"`는 각 위치 인수를 독립적인 단어로 보존한다.

Pipeline은 앞 명령의 stdout을 다음 명령의 stdin에 연결한다. stderr는 별도의 스트림으로서 명시적으로 리다이렉션하지 않으면 일반적으로 기존 stderr 연결을 유지한다. 프로그램들은 순차적으로 하나씩 완료되는 것이 아니라 동시에 실행될 수 있다. Pipe가 가득 차면 쓰는 프로세스가 기다릴 수 있다.

![Figure II-2. Shell pipeline and redirection](assets/pipeline.png){width=98%}

```bash
grep ERROR run.log | sort | uniq -c > counts.txt
```

`grep`은 오류가 포함된 줄을 선택하고 `sort`는 동일한 줄이 인접하도록 정렬하며 `uniq -c`는 연속된 동일 줄의 개수를 센다. `>`는 파일을 생성하거나 기존 파일을 잘라낸다. Bash에서 기본 pipeline exit status는 마지막 명령의 상태이며 `set -o pipefail`을 사용하면 앞 명령의 실패도 감지할 수 있다. 다만 grep의 exit status 1은 결과 없음이므로 이를 항상 실행 오류로 해석하지 않는다.
