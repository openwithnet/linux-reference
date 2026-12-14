# Part 0. Linux의 이해와 활용 지도

**OpenWith Linux Reference — v1.0 Release Candidate**  
HK Yoon | 2026-12-14 | Open Knowledge

## 0.1 이 Reference의 목적과 범위

Linux를 제대로 활용하기 위해 수백 개의 명령어를 모두 기억할 필요는 없다. 그러나 자신이 해결하려는 문제가 Linux의 어느 기술 영역에 속하는지, 어떤 종류의 도구를 이용해야 하는지 판단할 수 있어야 한다.

예를 들어 연구자가 원격 서버에서 Python 프로그램을 실행하던 중 프로그램이 갑자기 종료되었다고 가정하자. 그 원인은 Python 코드의 오류일 수도 있지만, 다음과 같은 시스템 차원의 문제일 수도 있다.

| 문제의 가능성 | 조사에 이용할 도구 |
|---|---|
| 메모리 부족 | `free`, `vmstat`, `dmesg` |
| 저장 공간 부족 | `df`, `du` |
| 파일 접근 권한 | `ls -l`, `stat`, `id` |
| 실행 환경 및 라이브러리 | `env`, `which`, `ldd` |
| 프로세스 종료 또는 Signal | `ps`, `journalctl` |
| 원격 연결 장애 | `ssh`, `ip`, `ss` |
| GPU 자원 부족 | `nvidia-smi` |

이때 중요한 능력은 명령어의 암기가 아니라 문제의 성격을 파악하고 적절한 도구를 선택하는 능력이다. Linux Reference는 이러한 능력을 지원하기 위한 기술 지식 기반이다. 위의 도구는 원인에 대한 단서를 제공할 뿐, 단일 명령의 출력만으로 원인을 확정할 수는 없다. 예를 들어 종료된 프로세스는 `ps`에서 보이지 않으며 커널 로그는 권한 때문에 읽지 못할 수도 있다.

본 Reference는 Linux for Scientists & AI Developers와 독립적인 지식 기반이다. 교재는 순차적 학습과 실습을, Reference는 필요할 때 찾아가는 기술 설명과 비교 및 실행 예제를 제공한다. Linux, Shell, 시스템 기반 기술을 다루며 Docker, Podman, Apptainer CLI의 상세 Reference는 제외한다. Container의 Linux 기반 원리는 설명한다.

## 0.2 Linux 생태계

일반적으로 Linux라는 용어는 Linux Kernel뿐만 아니라 Shell, System Library, Utility, System Service 등을 포함한 전체 실행 환경을 가리키는 데 사용된다.

![Figure 0-1. Simplified Linux Software Architecture. 실제 호출 경로는 프로그램에 따라 다르며 모든 요청이 그림의 각 계층을 순차적으로 통과하는 것은 아니다.](assets/linux-layers.png){width=95%}

Linux Kernel은 CPU, 메모리, 파일시스템, 네트워크 인터페이스 등의 시스템 자원을 관리한다. 반면 Bash나 `ls`, `grep`과 같은 도구는 일반적으로 User Space에서 실행된다. 이 구분을 이해하면 Linux 명령어의 종류와 역할, 배포판별 차이 및 Embedded Linux에서 발생하는 호환성 문제를 훨씬 쉽게 이해할 수 있다.

Unix는 역사적으로 발전한 운영체제 계열과 설계 전통을 가리키며 Linux는 독립적으로 개발된 Unix-like kernel이다. GNU 프로젝트의 컴파일러, 라이브러리, 유틸리티 등과 결합한 배포판을 GNU/Linux라고 부르기도 한다. POSIX는 프로그램과 Shell의 인터페이스에 관한 표준으로, 특정 배포판의 이름이 아니다. Linux에서 동작하는 모든 명령어나 옵션이 POSIX 표준에 포함되는 것은 아니다.

## 0.3 Linux 시스템 구조

User Space의 프로그램은 파일을 읽거나 네트워크 연결을 만들 때 운영체제의 서비스를 사용한다. 대표적으로 `open`, `read`, `write`와 같은 시스템 호출 또는 이를 감싸는 라이브러리 함수를 이용한다. Kernel Space는 이러한 요청을 처리하고 접근 권한을 검사하며 하드웨어와의 상호작용을 조정한다. Shell은 Kernel 자체가 아니다. Shell을 종료해도 시스템은 동작할 수 있다.

예를 들어 `cat sample.tsv`를 실행하면 Shell은 명령 이름을 해석하고 외부 프로그램인 cat을 실행한다. cat은 파일을 열고 데이터를 읽어 표준 출력으로 전달한다. 터미널에 표시되는지, 다른 프로그램에 전달되는지, 파일에 기록되는지는 표준 출력의 연결에 달려 있다.


### Kernel, Shell, Utility 및 Application의 관계

![Figure 0-4. User-space components and kernel services](assets/system-relationships.png){width=95%}

Shell, Utility, Application 및 Service는 User Space에서 동작하는 프로그램 유형이다. 이들은 반드시 순차적인 계층을 구성하지 않는다. Shell은 외부 프로그램을 실행할 수 있지만 GUI Application이나 시스템 서비스는 Shell 없이도 실행된다. 프로그램은 라이브러리를 통해 또는 직접 시스템 호출을 이용하여 Kernel의 서비스를 요청한다. Kernel은 CPU, Memory, Filesystem, Device 및 Network를 관리한다. Network는 독립된 단일 소프트웨어 계층이 아니라 하드웨어부터 커널의 프로토콜 구현, User Space의 라이브러리와 도구, 응용프로그램까지 걸치는 기능 영역이다.

![Figure 0-5. Shell built-ins, syntax and external commands](assets/shell-relationships.png){width=95%}

Shell은 입력을 분석하며 Alias, Function, Built-in 및 외부 명령을 구분한다. `cd`, `export`는 현재 Shell의 상태를 변경하는 built-in이며, `|`, `>`, `&&`는 Shell이 해석하는 연산자이다. `ls`, `grep`, `find`는 일반적으로 외부 실행 파일이다. 명령 해석과 확장의 정확한 순서는 Shell Reference에서 다룬다.

![Figure 0-6. Networking across user and kernel space](assets/network-relationships.png){width=95%}

`ssh`, `curl`, `dig` 등은 네트워크 서비스를 이용하는 User-space 도구이며 `ip`, `ss`는 커널의 네트워크 상태를 조사하거나 설정하는 도구이다. Socket API, TLS 라이브러리, 이름 해석, Netlink 등의 역할은 서로 다르다. 모든 도구가 TCP 연결을 생성하는 것은 아니다. Kernel의 TCP/IP, Routing, Firewall 및 Interface 기능은 Part VI와 관련 Technical Notes에서 설명한다.

### Linux 시스템과 Reference의 대응 관계

| System area | Concept | Reference destination |
|---|---|---|
| Hardware | CPU, memory, disk, GPU, NIC | Part 0, IV, VII, IX; 향후 Embedded |
| Kernel | Process, memory, filesystem, network | Part II, IV, V, VI, Technical Notes |
| Shell | 해석, 확장, pipeline, scripting | Part I, Shell Reference |
| Utilities | 파일·텍스트·자원 관리 | Part II–VII |
| Applications | 개발 및 과학 도구 | Part VIII–IX |
| Networking | 원격 실행, 전송, DNS, socket | Part VI; Network & API Programming 연계 |
| Scientific workflows | Bioinformatics, HPC, AI | Part IX |

이 표는 시스템의 개념적 구조를 본 Reference의 실제 탐색 구조와 연결한다. 예를 들어 파일을 복사하려면 Part II의 파일 조작 그룹을, 원격 서버에서 분석을 실행하려면 Part VI와 Part IV를 함께 참조한다. 시스템 프로그래밍, Embedded Linux, Real-time Linux는 장기 확장 대상이다.

| Reader goal | Start here | Continue with |
|---|---|---|
| 전체 구조 이해 | Part 0 | Technical Notes |
| 파일 작업 | Part II | Shell Reference |
| Shell 활용 | Part I | Shell Reference, Part III |
| 원격 서버 작업 | Part VI | Part IV–V |
| 시스템 장애 진단 | Part IV, VI, VII | Technical Notes |
| 과학 계산 및 AI | Part IX | Part IV, VI, VIII |

## 0.4 Linux 배포판

| 구분 | 기준 | 적용 범위 |
|---|---|---|
| Primary OS | Ubuntu 24.04 LTS | 집필 기준, 검증 예정 |
| Shell | Bash | 기본 Shell Reference |
| Standard | POSIX | 표준과 이식성 |
| Utilities | GNU Utilities | 기본 명령어 |
| Init | systemd | 서비스 관리 |
| Packages | APT / dpkg | Debian 계열 |
| Alternative | Fedora / RHEL | DNF / RPM 차이 |
| Lightweight | BusyBox | 장기 Embedded Linux |
| Windows | WSL2 / Ubuntu VM | 실습 환경 후보 |

배포판은 Kernel과 User Space 구성요소, 패키지 관리, 설정, 업데이트 정책 등을 함께 제공한다. 같은 `ls`라는 이름이라도 GNU와 BusyBox의 구현 및 옵션은 다를 수 있다. Ubuntu에서 작성한 스크립트를 경량 임베디드 환경에 이식할 때 GNU 확장 옵션의 지원 여부를 확인해야 한다.

| 명령 | 소속 및 구현 |
|---|---|
| `ls`, `cp`, `mv` | GNU Coreutils |
| `cd`, `export` | Shell Built-in |
| `find`, `xargs` | GNU Findutils |
| `ps`, `free`, `top` | procps-ng |
| `lsblk`, `mount` | util-linux |
| `ip`, `ss` | iproute2 |
| `systemctl` | systemd |
| `apt` | Debian/Ubuntu package management |
| `dnf` | Fedora/RHEL package management |

## 0.5 Terminal, Shell 및 명령어

Terminal은 문자 기반 입출력을 위한 인터페이스이며 Shell은 명령어를 해석하는 프로그램이다. GUI의 terminal emulator는 터미널 기능을 제공하고 보통 그 내부에서 Shell을 실행한다. SSH 연결에서는 원격 시스템의 Shell을 이용할 수 있다. `pwd`는 현재 작업 디렉터리를 알려 주며 `cd`는 Shell 자신의 작업 디렉터리를 변경한다. 따라서 일반 외부 프로그램이 자신의 디렉터리를 변경한 뒤 종료해도 부모 Shell의 작업 디렉터리가 바뀌지는 않는다.

## 0.6 Linux 명령어의 구성

```bash
ls -lh -- "sample data"
```

`ls`는 명령 이름, `-lh`는 `-l`과 `-h`를 결합한 옵션, `--`는 GNU ls에서 옵션의 종료 표시, `"sample data"`는 하나의 파일명 인수이다. 인용부호는 Shell이 제거하며 프로그램은 공백을 포함한 하나의 인수를 받는다. 모든 프로그램이 짧은 옵션 결합이나 `--`를 지원하는 것은 아니므로 해당 명령의 문법을 확인한다. `|`, `>`, `&&`는 보통 프로그램의 옵션이 아니라 Shell이 해석하는 연산자이다.

## 0.7 Linux 기능별 지식 지도

![Figure 0-2. Functional Knowledge Map of Linux](assets/functional-map.png){width=98%}

Interaction은 Shell과 Terminal을 통해 명령을 실행하는 영역이다. Data는 파일과 디렉터리, 텍스트 처리, 저장장치의 계층을 포함한다. Computation은 Process, CPU, Memory, GPU의 사용과 관찰을 다룬다. Connectivity는 네트워크와 원격 컴퓨팅, Administration은 권한과 서비스 및 로그, Development는 빌드·디버깅·실행 환경을 포괄한다. 이 영역은 서로 배타적이지 않다. 연구 워크플로에서는 원격 서버에서 데이터를 받아 병렬 분석하고 자원을 관찰하며 결과의 무결성을 확인하는 등 여러 영역의 도구를 함께 사용한다.

## 0.8 Linux 명령어 지도

![Figure 0-3. Linux Command Landscape — 대표 명령어를 중심으로 한 기능별 Map](assets/command-map.png){width=98%}

명령어의 이름을 알고 있으면 A–Z Index를, 해결할 문제만 알고 있으면 Task-oriented Index를 사용한다. 예를 들어 디스크가 가득 찬 경우 `df`로 파일시스템 사용량을 확인하고 `du`로 파일 및 디렉터리 사용량을 탐색하며 `lsblk`로 장치 구성을 확인할 수 있다. 세 명령은 동일한 대상의 동일한 수치를 표시하는 도구가 아니다.

## 0.9 Shell의 이해

```bash
find "$DATA_DIR" -type f -name '*.tsv' -print0 |
    xargs -0 -r sha256sum > checksums.txt
```

이 예에서는 먼저 Shell이 변수 `DATA_DIR`를 확장한다. 큰따옴표는 공백이 포함된 경로를 하나의 인수로 유지한다. 작은따옴표는 `*.tsv`가 Shell에서 파일명 목록으로 확장되는 것을 방지한다. 패턴은 find가 해석한다. `-print0`은 NUL로 구분된 경로를 출력하고 `xargs -0`은 이를 인수로 구성한다. GNU xargs의 `-r`은 입력이 비어 있을 때 명령을 실행하지 않는다. `>`는 출력 파일을 생성하거나 기존 내용을 잘라낸다. 출력 파일을 탐색 대상의 기존 TSV 파일과 혼동하지 않도록 위치를 정하고 기존 manifest를 덮어쓰는지 확인한다. 이 예는 Bash/GNU 환경을 전제로 한다.

## 0.10 학습 및 참조 경로

| 독자 | 활용 경로 |
|---|---|
| Linux Beginner | Shell → Files → Text Processing |
| Life Scientist | Files → Data Processing → Remote Computing |
| Bioinformatician | Shell → Pipeline → Scientific Tools → HPC |
| AI Engineer | Execution Environment → GPU → Process & Resource |
| Professional Programmer | Shell → Development → Debugging → System Programming |
| System Engineer | Storage → Network → Services → Security |
| Embedded Developer | System Programming → Devices → Real-time Linux |

입문자는 순차적 교재를 병행하고 Reference에서는 필요한 명령어를 찾는다. 전문 사용자는 비교 페이지와 원리 설명을 오가며 문제를 해결할 수 있다. 후속 M03–M08은 아직 개발 예정인 영역이며 현재 완성된 Reference가 아니다.

## 0.11 Reference 활용 방법

A–Z, 기능별 분류, 작업별 분류, Quick Reference, Comparison, Recipe는 하나의 Canonical Entry로 연결한다. 기능별 그룹에서 명령어의 공통 목적과 차이를 먼저 설명하고, 각 명령어의 의미와 간단한 실행 예제를 자연스럽게 연결한다. 13개 항목은 내부 완전성 기준으로 유지하되 독자에게 획일적인 번호 목록을 강요하지 않는다. 주요 옵션은 목적별로 분류한다. 복잡한 명령은 상세 설명 및 그림을 제공한다. 예제는 가능한 한 독립적인 fixture로 실행하며 실행 결과와 문서에 근거한 설명을 구분한다.

## 0.12 실행 및 검증 환경

Ubuntu 24.04 LTS와 Bash를 목표 기준으로 한다. 현재 작업 환경은 Debian GNU/Linux 13이며 이 환경에서 검증한 예제를 Ubuntu에서도 실행했다고 주장하지 않는다. WSL2, VM, Native Linux, HPC, GPU 및 BusyBox는 서로 다른 기능을 제공할 수 있다. 특히 장치, 서비스, 권한 및 네트워크의 동작은 실제 배치 환경에서 별도 확인한다.

```bash
cat /etc/os-release
uname -r
bash --version
ls --version
```

환경을 기록하면 다른 시스템에서 결과가 달라질 때 원인을 좁힐 수 있다. `uname -r`은 Kernel 버전이지 배포판 버전이 아니다.

## 0.13 표기 규칙

`COMMAND [OPTION]... [FILE]...`에서 대괄호는 선택적 구성요소, 줄임표는 반복 가능성을 나타낸다. 실제 실행할 때 문법 설명의 대괄호를 그대로 입력하지 않는다. 다만 `[` 명령과 `[[` Shell 구문에서는 대괄호 자체가 문법의 일부이다. 코드 블록에는 복사 가능한 명령을 제공하고 출력은 구분하여 표시한다. 시스템별 값은 고정된 기대값으로 간주하지 않는다.

## 0.14 안전한 사용

조회 명령과 상태 변경 명령을 구별한다. `rm`, `mv`, `chmod`, `dd`, `mkfs`, `mount`, `sudo`는 사용 상황에 따라 데이터 손실이나 접근 장애를 일으킬 수 있다. 실습은 임시 디렉터리의 합성 데이터로 수행하고 실제 장치에 대한 쓰기 작업은 이 단계에서 검증하지 않는다. 원격 서버에서 명령을 실행하기 전 현재 호스트와 경로를 확인한다. 권한 문제를 무조건 sudo로 우회하지 않는다.

## 0.15 참고자료 및 추가 학습

- GNU Coreutils Manual: https://www.gnu.org/software/coreutils/manual/
- GNU Bash Reference Manual: https://www.gnu.org/software/bash/manual/
- GNU Findutils Manual: https://www.gnu.org/software/findutils/manual/
- Linux man-pages: https://man7.org/linux/man-pages/
- POSIX: https://pubs.opengroup.org/onlinepubs/9799919799/
- Siever, Figgins, Love & Robbins, Linux in a Nutshell, 6th ed., 2009.
- Barrett, Linux Pocket Guide, 4th ed., 2024.
- Robbins, Linux Programming by Example: The Fundamentals.
- Pelz, Fundamentals of Linux, 2018.
- Blum, Linux Fundamentals, 2nd ed., 2023.

참고 도서는 범위 및 설명 방식의 비교 기준이다. 본문과 그림은 독립적으로 작성하며, 공식 링크의 현행 접근성 및 버전 전수 검증은 별도로 수행한다.
