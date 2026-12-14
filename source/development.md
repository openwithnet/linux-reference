# Part VIII. 소프트웨어 개발 도구

## 소스코드에서 실행 파일까지

C 프로그램은 일반적으로 전처리, 컴파일, 어셈블, 링크를 거쳐 실행 파일로 만들어진다. 컴파일러 Driver는 이러한 단계들을 조정한다. 빌드 도구는 여러 파일의 의존성과 변경 여부를 바탕으로 필요한 작업을 실행한다. 아래 실습은 임시 디렉터리에 다음 파일을 만들어 수행한다.

```c
#include <stdio.h>
int main(void) { puts("OpenWith"); return 0; }
```

파일명은 `hello.c`이다.

| 도구 | 역할 |
|---|---|
| `gcc`, `clang` | 소스코드 컴파일 및 링크 |
| `make`, `cmake`, `ninja` | 빌드 작업 관리 및 생성 |
| `readelf`, `nm`, `objdump` | 바이너리 구조와 심볼 관찰 |
| `gdb`, `strace` | 실행 동작 조사 |

### gcc — C 프로그램 빌드 {#cmd-gcc}

```bash
gcc -Wall -Wextra -g hello.c -o hello
./hello
```

`-Wall`, `-Wextra`는 여러 경고를 활성화하며 `-g`는 디버깅 정보를 포함한다. `-o`는 출력 파일 이름이다. `-c`를 추가하면 링크 없이 Object File을 생성한다. 컴파일 성공은 프로그램이 과학적으로 올바른 계산을 한다는 보장이 아니다.

**컴파일과 링크 분리**

-c는 Object File을 생성하며 실행 파일을 만들지 않는다. 여러 소스 파일을 개별 컴파일한 뒤 링크하면 변경된 부분만 다시 빌드할 수 있다.

```bash
gcc -Wall -g -c hello.c -o hello.o
gcc hello.o -o hello
./hello
```

OpenWith가 출력된다. 헤더를 찾지 못하는 오류와 undefined reference 같은 링크 오류는 서로 다른 단계에서 발생한다.

### g++ — C++ 프로그램 빌드 {#cmd-g-plus-plus}

```bash
g++ -Wall -g hello.cpp -o hello_cpp
```

앞의 hello.c를 hello.cpp로 복사하여 실습할 수 있다. C++ 소스를 컴파일하고 기본적으로 필요한 C++ 런타임 라이브러리도 링크한다. gcc와 g++의 언어 및 링크 기본값을 구별한다.

**C++ 표준과 링크**

C++의 언어 표준을 명시하면 컴파일러 기본값에 따른 차이를 줄일 수 있다. 다음은 앞의 hello.cpp를 이용한다.

```bash
g++ -std=c++17 -Wall -Wextra hello.cpp -o hello_cpp
./hello_cpp
```

OpenWith가 출력된다. -std는 언어 모드를 선택하며 모든 라이브러리 및 플랫폼 호환성을 보장하지 않는다.

### clang — LLVM 기반 C 컴파일러 Driver {#cmd-clang}

```bash
clang -Wall -Wextra -g hello.c -o hello_clang
```

GCC와 유사한 기본 옵션을 사용할 수 있으나 모든 확장 옵션이나 진단 결과가 같지는 않다. 복수 컴파일러에서 확인하는 것은 이식성 검토에 유용하다.

**구문 검사와 진단**

-fsyntax-only는 구문 및 의미 검사를 수행하지만 Object File을 만들지 않는다. 실제 실행 검증과는 구별된다.

```bash
clang -Wall -Wextra -fsyntax-only hello.c
```

정상 소스에서는 보통 출력 없이 성공한다. 컴파일러별 경고의 차이는 표준 준수 및 이식성 검토의 단서가 된다.

### make — 의존성에 기반한 빌드 실행 {#cmd-make}

```makefile
hello: hello.c
	gcc -Wall -g hello.c -o hello
```

위 내용을 Makefile로 저장한다. Recipe 행의 들여쓰기는 기본적으로 Tab이다.

```bash
make hello
```

대상 파일과 선행 파일의 수정 시각을 바탕으로 필요한 작업을 실행한다. Makefile을 신뢰할 수 있는지 확인한 후 실행한다. `make -n`은 일반적인 Recipe의 실행 계획을 확인하는 데 유용하지만 모든 Makefile의 무부작용을 보장하지는 않는다.

### cmake — 빌드 구성 생성 {#cmd-cmake}

```cmake
cmake_minimum_required(VERSION 3.16)
project(Hello C)
add_executable(hello hello.c)
```

위 내용을 CMakeLists.txt로 저장한다.

```bash
cmake -S . -B build
cmake --build build
```

소스 디렉터리와 빌드 디렉터리를 분리하고 빌드 구성을 생성한 후 실제 빌드 도구를 호출한다. CMake 자체를 컴파일러와 혼동하지 않는다.

### ninja — 빌드 규칙 실행 {#cmd-ninja}

```bash
cmake -S . -B build-ninja -G Ninja
ninja -C build-ninja
```

CMake로 생성한 Ninja 규칙을 실행한다. 빌드 구성 생성과 실행을 구분한다. 기존에 다른 Generator로 생성한 디렉터리를 재사용하지 않는다.

**빌드 계획 조회**

Ninja는 이미 생성된 빌드 규칙을 실행한다. CMake와 같은 구성 도구를 대체하는 것이 아니다. 앞의 build-ninja 디렉터리가 준비되었다고 가정한다.

```bash
ninja -C build-ninja -n
ninja -C build-ninja -v
```

-n은 실행 계획을 표시하고 -v는 실제 빌드 명령을 표시한다. 변경된 파일이 없으면 수행할 작업이 없을 수 있다. 신뢰하는 프로젝트에서만 실행한다.

## 실행 파일과 라이브러리 관찰

### readelf — ELF 구조 조사 {#cmd-readelf}

```bash
readelf -h hello
readelf -S hello
```

첫 줄은 ELF Header, 두 번째는 Section Header를 조회한다. 대상 아키텍처와 파일 종류, Section 정보를 조사하는 데 유용하다. 프로그램을 실행하지 않고 파일 구조를 분석한다.

**실행 파일과 동적 의존성**

ELF Header는 아키텍처와 파일 유형을, Program Header는 로더가 사용할 Segment 정보를 보여준다. Section과 Segment는 같은 개념이 아니다.

```bash
readelf -l hello
readelf -d hello
```

동적 링크된 실행 파일에는 NEEDED 항목이 나타날 수 있다. 파일 자체의 선언을 조사하는 것이므로 라이브러리의 실제 로딩 성공까지 보장하지 않는다.

### nm — 심볼 조사 {#cmd-nm}

```bash
nm hello | grep ' main$'
```

심볼 테이블에서 main을 검색한다. 제거된 심볼이나 동적 심볼은 일반 출력에서 보이지 않을 수 있다. `nm -D`는 동적 심볼 조회에 사용한다.

**정의된 심볼과 미해결 심볼**

Object File에는 다른 파일이나 라이브러리에서 해결할 심볼이 남을 수 있다. -u는 미정의 심볼만 표시한다.

```bash
gcc -c hello.c -o hello.o
nm hello.o
nm -u hello.o
```

main은 정의된 코드 심볼이며 puts 등 외부 함수는 미정의 심볼로 표시될 수 있다. 최적화 및 컴파일러에 따라 외부 함수 이름은 달라진다.

### objdump — 바이너리 및 기계어 조사 {#cmd-objdump}

```bash
objdump -f hello
objdump -d hello
```

첫 번째는 파일 형식과 아키텍처 등을, 두 번째는 코드 Section의 Disassembly를 제공한다. `readelf`와 관찰 대상이 일부 겹치지만 기계어 분석에는 objdump가 유용하다.

**기계 명령어 관찰**

-d는 실행 코드의 역어셈블 결과를 제공한다. 소스코드와 기계 명령은 일대일 대응하지 않는다.

```bash
objdump -d hello | head -n 35
```

주소, 명령어 바이트, 어셈블리 표현을 볼 수 있다. 명령어 집합은 대상 CPU에 따라 달라진다. 디버깅 정보가 포함되었다면 -S로 소스 혼합 출력도 가능하다.

### ldd — 공유 라이브러리 의존성 조사 {#cmd-ldd}

```bash
ldd ./hello
```

직접 빌드한 신뢰할 수 있는 실행 파일이 로딩하는 공유 라이브러리를 조사한다. 신뢰할 수 없는 파일에 ldd를 사용하지 않는다. 정적 조사에는 `readelf -d FILE`을 활용할 수 있다.

**라이브러리 문제의 해석**

동적 링크된 프로그램에서 필요한 라이브러리가 발견되지 않으면 실행 자체가 실패할 수 있다. 직접 빌드한 신뢰할 수 있는 hello만 대상으로 한다.

```bash
ldd ./hello
readelf -d ./hello | grep NEEDED
```

ldd의 경로는 현재 환경의 해석 결과이고 NEEDED는 ELF에 기록된 의존성이다. 둘을 비교하면 선언과 실행 환경의 차이를 이해할 수 있다.

## 실행 오류 분석

### gdb — 프로그램 내부 상태 디버깅 {#cmd-gdb}

```bash
gdb ./hello
```

GDB에서 `break main`, `run`, `next`, `quit` 순으로 실습한다. Breakpoint를 지정하고 프로그램의 실행을 단계적으로 관찰한다. 소스코드 및 변수 정보는 디버깅 정보와 최적화 수준에 따라 달라진다.

**실행 중 변수 조사**

다음 예제는 앞에서 빌드한 hello를 대상으로 한다. -batch는 대화형 입력 없이 지정한 명령을 실행하며 -ex는 GDB 명령을 전달한다. main에서 멈추고 호출 스택을 확인한다.

```bash
gdb -batch -ex "break main" -ex run -ex bt ./hello
```

호출 스택에 main이 나타난다. 주소와 소스 위치는 빌드 및 환경에 따라 달라진다. 최적화된 프로그램에서는 변수나 호출 프레임이 생략될 수 있다.

### strace — System Call 관찰 {#cmd-strace}

```bash
strace -e trace=write ./hello
```

프로그램이 Kernel에 요청하는 write System Call을 관찰한다. GDB가 프로그램 내부 상태를 살펴보는 데 유용하다면 strace는 운영체제와의 상호작용을 관찰한다. 권한과 ptrace 정책에 따라 제한되며 로그에 민감한 정보가 포함될 수 있다.

**파일 열기 실패 조사**

프로그램이 파일을 읽지 못할 때 소스코드의 추측보다 실제 System Call의 반환값이 유용하다. 아래는 존재하지 않는 임시 경로를 조회하는 예제이다.

```bash
d=$(mktemp -d)
strace -e trace=openat cat "$d/missing.txt"
rmdir "$d"
```

openat 호출의 ENOENT는 해당 경로가 없음을 뜻한다. EACCES는 접근 거부를 의미한다. 라이브러리 로딩 호출도 함께 나타날 수 있다. ptrace 제한 환경에서는 실행이 실패할 수 있다.

## 버전 관리 및 Python 실행 환경

### git — 소스코드 변경 이력 관리 {#cmd-git}

```bash
git init demo-repo
cd demo-repo
printf 'OpenWith\n' > README.txt
git add README.txt
git status --short
```

새 실습 저장소에서 파일을 Staging Area에 추가한다. `git add`는 Commit을 생성하지 않는다. `git diff`는 일반적으로 작업 트리의 아직 Stage되지 않은 변경을, `git diff --cached`는 Stage된 변경을 보여준다. 민감한 데이터나 비밀 키를 저장소에 등록하지 않는다.

### python — Python 실행 환경 확인 {#cmd-python}

```bash
python3 --version
python3 -c 'import sys; print(sys.executable)'
```

실제로 사용되는 Python 인터프리터의 버전과 경로를 확인한다. Ubuntu에서는 python3 명령이 기본일 수 있으며 python이라는 이름의 존재를 가정하지 않는다.

**실행 환경 확인**

python이라는 이름이 Python 3를 가리킨다고 모든 배포판에서 가정할 수 없다. 현재 인터프리터와 패키지 환경을 함께 조사한다.

```bash
python -c "import sys; print(sys.executable); print(sys.version)"
```

실행 파일 경로와 버전을 확인한다. python이 없으면 python3를 사용한다. 패키지는 같은 인터프리터의 -m pip로 관리하는 것이 환경 혼동을 줄인다.

### venv — 독립적인 Python 패키지 환경 {#cmd-venv}

```bash
python3 -m venv .venv
. .venv/bin/activate
python -c 'import sys; print(sys.prefix)'
deactivate
```

venv는 독립 실행 명령이 아니라 Python 표준 라이브러리 모듈이다. Ubuntu에서 python3-venv 패키지가 필요할 수 있다. 활성화는 PATH 등을 조정하는 편의 기능이며 `.venv/bin/python`을 직접 실행할 수도 있다.

### pip — Python 패키지 조회 및 관리 {#cmd-pip}

```bash
. .venv/bin/activate
python -m pip --version
python -m pip list
```

`python -m pip`는 명시한 인터프리터의 pip를 실행한다. OS 관리 Python에 무분별하게 패키지를 설치하지 않고 가상환경을 사용한다. `pip freeze`는 설치 상태 기록에 유용하지만 플랫폼을 초월한 완전한 재현성을 보장하지는 않는다.

## 참고자료

- <https://gcc.gnu.org/onlinedocs/> — 컴파일 단계, 경고 및 최적화 옵션.
- <https://cmake.org/documentation/> — 빌드 구성 및 Generator 설명.
- <https://git-scm.com/docs> — 작업 트리, Index, Commit 및 명령어별 공식 설명.
- <https://docs.python.org/3/library/venv.html> — 가상환경 생성 및 활성화.


## 바이너리, 라이브러리와 개발 지원

실행 파일과 정적 라이브러리, 공유 라이브러리의 차이를 이해한 뒤 분석 도구를 선택한다. 아래 예제에서 hello.c는 이 Part의 기존 예제 파일이다.

| 명령어 | 역할 |
|---|---|
| `strings` | 바이너리에서 인쇄 가능한 문자열 조사 |
| `ld` | Object File 링크 |
| `ldconfig` | 공유 라이브러리 캐시 관리 |
| `ar` | 정적 라이브러리 Archive 관리 |
| `ltrace` | 동적 라이브러리 함수 호출 관찰 |
| `shellcheck` | Shell Script 정적 분석 |
| `pkg-config` | 라이브러리 빌드 설정 조회 |
| `vim` | 터미널 기반 텍스트 편집 |
| `nano` | 간단한 터미널 텍스트 편집 |
| `python3` | Python 3 인터프리터 실행 |

### strings — 바이너리에서 인쇄 가능한 문자열 조사 {#cmd-strings}

실행 파일 등에서 읽을 수 있는 문자열을 찾아 출력한다. -n은 최소 길이이다.

**예제**

```bash
gcc hello.c -o hello; strings -n 8 hello | grep OpenWith
```

OpenWith 문자열을 찾는다. 문자열 존재만으로 프로그램의 전체 동작을 판단할 수 없다.

### ld — Object File 링크 {#cmd-ld}

Object File과 라이브러리를 결합하는 Linker이다. C 프로그램에는 시작 코드와 표준 라이브러리 설정이 필요하므로 보통 gcc를 Driver로 사용한다.

**예제**

```bash
ld --version
```

Linker 버전을 확인한다. 직접 ld를 실행하는 것과 gcc가 내부적으로 링크를 수행하는 것을 구별한다.



**실제 링크와 심볼 해결**

두 Object File 사이의 미정의 심볼을 해결하는 과정을 확인한다. `add.c`에는 `int add(int a, int b) { return a+b; }`를 저장하고 `main.c`에는 `int add(int,int); int main(void) { return add(2,3)!=5; }`를 저장한다.

```bash
gcc -c add.c main.c
ld -r add.o main.o -o combined.o
nm combined.o | grep ' add$'
gcc combined.o -o demo
./demo
```

`-r`은 재배치 가능한 Object File을 생성하며 실행 파일을 직접 만드는 것이 아니다. 마지막 gcc가 실행 파일의 시작 코드와 런타임을 포함한다. 종료 상태 0은 이 예제의 합이 5임을 뜻한다. 라이브러리 순서와 미정의 심볼은 링크 오류의 주요 원인이다.

### ldconfig — 공유 라이브러리 캐시 관리 {#cmd-ldconfig}

공유 라이브러리 검색에 이용되는 캐시와 링크를 관리한다. -p는 현재 캐시 조회이다.

**예제**

```bash
ldconfig -p
```

캐시된 라이브러리 목록을 출력한다. 기본 실행은 시스템 설정에 영향을 줄 수 있으므로 조회 모드만 사용한다.



**링크 시점과 실행 시점의 구분**

```bash
readelf -d ./hello | grep NEEDED
ldconfig -p | grep 'libc.so'
```

첫 명령은 ELF에 기록된 의존성 이름을, 두 번째 명령은 시스템의 공유 라이브러리 캐시 후보를 보여준다. 캐시 조회가 실제 로딩 경로를 보장하지 않는다. `ldd`는 신뢰하는 실행 파일에 한정하여 실제 의존성 해석을 확인한다. `ldconfig`를 옵션 없이 관리자 권한으로 실행하는 예제는 시스템을 변경하므로 여기서는 제외한다.

### ar — 정적 라이브러리 Archive 관리 {#cmd-ar}

Object File을 하나의 Archive로 묶는다. r은 추가 또는 교체, c는 생성 메시지 억제, s는 심볼 색인 작성이다.

**예제**

```bash
gcc -c hello.c -o hello.o; ar rcs libdemo.a hello.o; ar t libdemo.a
```

hello.o가 표시된다. 정적 라이브러리는 실행 파일 자체가 아니다.



**재사용 가능한 라이브러리 예제**

앞의 add.c와 main.c를 이용한다.

```bash
gcc -c add.c -o add.o
ar rcs libadd.a add.o
ar t libadd.a
gcc main.c -L. -ladd -o demo
./demo
```

`ar t`는 add.o를 출력한다. `-L.`은 링크 시 검색 경로이고 `-ladd`는 libadd라는 이름의 라이브러리를 찾도록 한다. 이 실습 디렉터리에 동일한 이름의 공유 라이브러리가 없다고 가정한다. 일반적으로 Object File 뒤에 라이브러리를 배치하면 정적 링크의 심볼 해결 순서를 이해하기 쉽다.

### ltrace — 동적 라이브러리 함수 호출 관찰 {#cmd-ltrace}

프로그램의 라이브러리 호출을 추적한다. strace는 주로 System Call을 관찰한다.

**예제**

```bash
ltrace --version
```

도구 설치를 확인한다. 실제 추적은 권한, 동적 링크 방식, 최적화에 따라 제한될 수 있다.



**라이브러리 호출과 System Call 비교**

```bash
ltrace -e puts ./hello
strace -e trace=write ./hello
```

앞에서 빌드한 hello 프로그램을 대상으로 한다. 첫 명령은 동적 라이브러리 puts 호출을, 두 번째는 Kernel에 대한 write 요청을 관찰하는 예이다. 실제 출력은 아키텍처, 링크 방식 및 최적화에 따라 다르다. ptrace 권한이 필요한 실습이며 지원 환경에서 별도 검증한다.

### shellcheck — Shell Script 정적 분석 {#cmd-shellcheck}

실행하지 않고 Quoting과 변수 확장 등의 잠재적 문제를 탐지한다.

**예제**

```bash
printf '#!/bin/bash\nprintf "%%s\\n" "$HOME"\n' > demo.sh; shellcheck demo.sh
```

문제가 없다면 보통 출력 없이 성공한다. 정적 분석 성공이 실행의 정확성을 보장하지 않는다.

**정적 분석의 실제 활용**

공백이 포함된 파일명을 다룰 때 변수 확장을 인용하지 않으면 인수 분리가 발생한다. 다음 예제는 잘못된 스크립트를 실행하지 않고 분석만 한다.

```bash
printf '#!/bin/bash\ncat $1\n' > demo.sh
shellcheck demo.sh
```

인용되지 않은 변수 확장에 관한 경고가 나타날 수 있다. cat "$1"로 수정한다. 정적 분석과 실제 테스트는 서로 보완적이다.

### pkg-config — 라이브러리 빌드 설정 조회 {#cmd-pkg-config}

라이브러리의 컴파일 및 링크 플래그를 조회한다. --cflags와 --libs는 각각 해당 정보를 제공한다.

**예제**

```bash
pkg-config --version
```

설치된 구현 버전을 확인한다. 필요한 .pc 파일이 없으면 라이브러리가 존재해도 조회에 실패할 수 있다.



**동작 원리와 주요 옵션**

컴파일러는 헤더 파일의 위치를, Linker는 라이브러리의 위치와 이름을 알아야 한다. `.pc` 파일은 이러한 정보와 라이브러리 버전 및 의존성을 기술한다. pkg-config는 이를 읽어 필요한 플래그를 출력할 뿐 직접 컴파일하거나 패키지를 설치하지 않는다.

| 옵션 | 목적 |
|---|---|
| `--exists NAME` | 모듈 존재 여부를 종료 상태로 확인 |
| `--modversion NAME` | 모듈의 버전 조회 |
| `--cflags NAME` | 컴파일 플래그 조회 |
| `--libs NAME` | 링크 플래그 조회 |
| `--static --libs NAME` | 정적 링크에 필요한 추가 의존성 조회 |

**실무 활용**

zlib 개발 패키지가 설치된 환경에서 다음 C 파일을 `version.c`로 저장한다.

```c
#include <stdio.h>
#include <zlib.h>
int main(void) { puts(zlibVersion()); return 0; }
```

```bash
pkg-config --exists zlib && pkg-config --modversion zlib
gcc $(pkg-config --cflags zlib) version.c -o version $(pkg-config --libs zlib)
./version
```

출력은 설치된 zlib 버전이다. Ubuntu에서는 일반적으로 `zlib1g-dev`가 개발 헤더와 메타데이터를 제공한다. `PKG_CONFIG_PATH`는 추가 .pc 검색 경로이며 런타임 공유 라이브러리 검색 경로와 다르다. 위 명령은 신뢰할 수 있는 로컬 .pc 파일을 전제로 한다. 관련 명령어: `gcc`, `ld`, `ldconfig`, `cmake`.

### vim — 터미널 기반 텍스트 편집 {#cmd-vim}

Modal Editor로 명령 모드와 삽입 모드를 구분한다. i로 입력을 시작하고 Esc로 명령 모드로 돌아간다.

**예제**

```bash
vim demo.txt
```

임시 파일을 편집한다. :wq는 저장 후 종료, :q!는 변경을 저장하지 않고 종료한다.

**활용 및 해석**

임시 디렉터리의 `demo.txt`에서 실습한다. `i`를 눌러 문자열을 입력하고 Esc를 누른 뒤 `:wq`와 Enter로 저장하고 종료한다. 저장하지 않고 변경을 버리려면 `:q!`를 사용한다. `/sample`은 검색, `n`은 다음 일치 위치로 이동한다. 원본 연구 데이터는 복사본에서 편집한다.

### nano — 간단한 터미널 텍스트 편집 {#cmd-nano}

화면 하단의 단축키 안내를 이용하는 편집기이다.

**예제**

```bash
nano demo.txt
```

임시 파일을 편집한다. Ctrl+O는 저장, Ctrl+X는 종료이다. 터미널 키 입력이 필요하다.

**활용 및 해석**

임시 파일에서 텍스트를 입력한 뒤 Ctrl-o, Enter로 저장하고 Ctrl-x로 종료한다. Ctrl-w는 문자열 검색이다. 화면의 `^`는 Ctrl 키를 의미한다. 저장하지 않은 변경이 있는 경우 종료 과정에서 확인을 요구할 수 있다.

### python3 — Python 3 인터프리터 실행 {#cmd-python3}

배포판에서 python과 python3의 연결 상태가 다를 수 있다. Python 3 실행을 명시할 때 python3를 사용한다.

**예제**

```bash
python3 -c 'print(sum([1, 2, 3]))'
```

6이 출력된다. 패키지 설치는 python3 -m pip 및 가상 환경과 연결하여 이해한다.

**모듈 검색과 실행 환경**

현재 사용 중인 인터프리터와 가상 환경의 위치를 기록하면 분석 재현성에 도움이 된다.

```bash
python3 -c "import sys; print(sys.executable); print(sys.prefix); print(sys.base_prefix)"
```

가상 환경에서는 일반적으로 prefix와 base_prefix가 다르다. 단순히 Python 버전이 같다는 사실만으로 의존성이 동일하다고 판단하지 않는다.

