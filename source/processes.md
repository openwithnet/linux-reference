# Part IV. 프로세스와 실행 제어

## 프로그램, 프로세스, Job의 관계

프로그램은 실행 가능한 코드와 데이터를 포함한 저장된 대상이고, 프로세스는 프로그램을 실행하는 운영체제의 자원 관리 단위이다. 같은 Python 파일을 두 번 실행하면 서로 다른 프로세스가 생성될 수 있다. 각 프로세스에는 PID, 가상 주소 공간, 열린 파일 등의 실행 상태가 있다. Shell의 Job은 하나의 명령 또는 Pipeline을 관리하기 위한 단위이며 여러 프로세스를 포함할 수 있다.

![그림. Shell Job과 프로세스의 관계](assets/process-flow.png){width=94%}

프로세스의 관찰과 제어를 구분해야 한다. `ps`는 특정 시점의 정보를 조회하고 `top`은 변화하는 상태를 지속적으로 관찰한다. `pgrep`은 조건에 맞는 PID를 찾으며 `kill`은 Signal을 전달한다. Signal 전달이 항상 종료를 의미하지는 않는다.

## 프로세스 관찰

| 명령어 | 관찰 방식 | 적합한 용도 |
|---|---|---|
| `ps` | 순간 상태 | PID, 상태, 실행 명령 확인 |
| `pstree` | 부모와 자식 관계 | 작업이 만든 하위 프로세스 파악 |
| `pgrep` | 이름 또는 속성 검색 | 관련 PID 찾기 |
| `top` | 반복 관찰 | CPU와 메모리 사용 추세 |

### ps — 프로세스 상태 조회 {#cmd-ps}

`ps`는 프로세스의 현재 상태를 표 형태로 출력한다. 여러 문법 계열의 옵션을 제공하므로 `ps aux`와 `ps -ef`는 동일한 옵션 문법이 아님에 주의한다.

| 사용 형식 | 의미 |
|---|---|
| `ps -ef` | 전체 프로세스의 상세 목록 |
| `ps aux` | BSD 스타일의 전체 프로세스 조회 |
| `ps -p PID` | 특정 PID 조회 |
| `ps -o ...` | 출력 필드 선택 |

```bash
ps -p $$ -o pid,ppid,stat,comm
```

현재 Shell의 PID, 부모 PID, 상태 및 명령어 이름을 확인한다. 값은 실행 환경에 따라 달라진다. `R`은 실행 중이거나 실행 가능한 상태, `S`는 인터럽트 가능한 대기, `D`는 인터럽트 불가능한 대기, `T`는 정지 상태, `Z`는 종료되었으나 부모가 아직 회수하지 않은 상태를 뜻한다. 부가 기호가 뒤따를 수 있다.

**실무 활용**

```bash
ps -eo pid,comm,%cpu,%mem --sort=-%cpu | head -n 6
```

CPU 사용률이 높은 프로세스를 조사한다. procps의 `ps` CPU 사용률은 대체로 프로세스 수명에 걸친 비율이므로 순간 CPU 부하를 알고 싶다면 `top` 등의 도구를 함께 사용한다.

### pstree — 프로세스 계층 조회 {#cmd-pstree}

프로세스가 다른 프로세스를 시작하면 부모와 자식 관계가 생긴다. `pstree`는 이러한 관계를 트리로 보여준다. 프로그램 실행이 예상보다 많은 하위 프로세스를 생성할 때 유용하다.

```bash
pstree -p $$
```

현재 Shell을 루트로 하여 하위 프로세스 및 PID를 확인한다. `-a`는 인수 표시, `-s`는 부모 계층 표시이다. 시스템에 따라 psmisc 패키지가 필요하다.

### pgrep — 조건에 맞는 프로세스 찾기 {#cmd-pgrep}

프로세스 이름 또는 사용자 등의 조건에 맞는 PID를 출력한다. `ps | grep`보다 검색 목적이 분명하고 검색 명령 자체가 결과에 포함되는 문제를 피하기 쉽다.

```bash
sleep 30 &
worker=$!
pgrep -P "$$" -x sleep
kill "$worker"
wait "$worker" 2>/dev/null || :
```

이 예제는 자신의 Shell에서 시작한 테스트 프로세스만 종료한다. `-x`는 이름 전체 일치, `-f`는 전체 명령행 패턴, `-P`는 부모 PID, `-u`는 유효 사용자 기준이다. 검색 결과는 여러 개일 수 있으며, PID가 재사용될 가능성도 고려한다.

### top — 자원 사용 상태의 반복 관찰 {#cmd-top}

`top`은 프로세스와 시스템 자원 사용 상태를 주기적으로 갱신한다. 장시간 실행되는 작업의 CPU 및 메모리 변화 관찰에 적합하다.

```bash
top -b -n 1 -p $$
```

`-b`는 비대화형 출력, `-n 1`은 한 번 갱신 후 종료, `-p`는 PID 제한이다. 대화형 화면에서는 `P`로 CPU, `M`으로 메모리 사용 기준 정렬을 선택하고 `q`로 종료할 수 있다. CPU 비율의 의미는 스레드 및 표시 모드에 따라 달라진다.

## Signal과 프로세스 제어

Signal은 프로세스에 특정 사건을 알리는 운영체제의 메커니즘이다. SIGTERM은 일반적으로 정상 종료를 요청하고 SIGKILL은 강제 종료를 일으킨다. SIGSTOP은 실행을 정지시키고 SIGCONT는 재개한다. SIGKILL과 SIGSTOP은 프로세스가 포착하거나 무시할 수 없다.

| 명령어 | 대상 지정 | 사용 시 주의 |
|---|---|---|
| `kill` | PID 또는 Bash Job 지정자 | 대상 PID 확인 |
| `pkill` | 이름이나 속성에 대한 조건 | 먼저 pgrep으로 대상 확인 |

### kill — 프로세스에 Signal 전달 {#cmd-kill}

`kill`이라는 이름과 달리 모든 Signal이 종료를 일으키는 것은 아니다. 기본 Signal은 SIGTERM이다. 정리 작업이 필요한 연구 프로그램에는 우선 정상 종료 기회를 주는 것이 적절하다.

```bash
sleep 30 &
worker=$!
kill -STOP "$worker"
kill -CONT "$worker"
kill -TERM "$worker"
wait "$worker" 2>/dev/null || :
```

`$!`은 가장 최근에 시작한 비동기 작업의 PID이다. `kill -l`은 Signal 목록을 표시하고 `kill -0 PID`는 Signal을 실제 전달하지 않고 대상 및 권한을 검사한다. 성공이 프로세스의 정상 상태를 보장하지는 않는다. 다른 사용자의 작업에는 권한이 필요하다.

### pkill — 조건을 이용한 Signal 전달 {#cmd-pkill}

PID 목록을 직접 입력하는 대신 `pgrep`과 유사한 조건으로 대상을 지정한다. 동일한 이름의 작업이 여러 개 있을 수 있으므로 대상 범위를 먼저 확인한다.

```bash
sleep 30 &
worker=$!
pgrep -P "$$" -x sleep
pkill -TERM -P "$$" -x sleep
wait "$worker" 2>/dev/null || :
```

이 예제는 별도의 실습 Shell에서 실행한다. 같은 Shell에서 실행 중인 다른 `sleep` 작업도 조건에 일치할 수 있다. 실제 연구 환경에서는 PID를 확인하여 개별 작업을 종료하는 방식이 더 적절할 수 있다.

## Shell Job과 장시간 실행

Shell은 Foreground와 Background 작업을 관리한다. Background 작업은 Shell이 다음 명령을 입력받을 수 있게 하지만, 세션 종료 이후에도 작업이 지속된다는 보장은 없다. 대화형 Job Control과 장시간 원격 실행은 구별한다.

| 명령어 | 주요 기능 |
|---|---|
| `jobs` | 현재 Shell의 Job 목록 |
| `bg` | 정지된 Job을 Background에서 재개 |
| `fg` | Job을 Foreground로 이동 |
| `wait` | 자식 작업의 종료 대기 및 상태 수집 |
| `nohup` | SIGHUP을 무시하도록 실행 |

### jobs — 현재 Shell의 Job 조회 {#cmd-jobs}

`jobs`는 시스템 전체 프로세스가 아니라 현재 Shell이 관리하는 Job을 조회한다. `-l`은 PID를 함께 표시한다.

```bash
sleep 30 &
worker=$!
jobs -l
kill "$worker"
wait "$worker" 2>/dev/null || :
```

**PID와 Job 번호의 차이**

Job 번호는 현재 대화형 Shell이 관리하는 작업 번호이고 PID는 운영체제의 프로세스 식별자이다.

```bash
sleep 30 &
jobs -l
wait $!
```

jobs -l은 Job 번호와 PID를 함께 보여준다. wait는 자식 작업이 종료될 때까지 기다린다. 다른 Shell에서 시작한 작업은 현재 jobs 목록에 나타나지 않는다.

### bg — 정지된 Job을 Background에서 재개 {#cmd-bg}

대화형 Bash에서 Foreground 작업 중 Ctrl-Z를 누르면 일반적으로 작업이 정지된다. `bg`는 이 작업을 Background에서 다시 실행한다.

```bash
# 대화형 Bash에서 실행: sleep 30 후 Ctrl-Z 입력
bg %1
```

`%1`은 Job 번호 1을 뜻한다. 실제 번호는 `jobs`로 확인한다. 터미널 입력을 요구하는 Background 작업은 다시 정지될 수 있다.

**동작 원리와 활용**

정지된 Job을 백그라운드에서 계속 실행한다. 현재 대화형 Shell의 Job Control이 활성화되어 있어야 한다.

```bash
sleep 60
# Ctrl-Z를 눌러 정지한 뒤
jobs
bg %+
jobs
```

현재 Job이 Running 상태로 바뀐다. 대화형 터미널에서 직접 확인하며 실습 후 wait로 종료를 기다린다.

### fg — Job을 Foreground로 이동 {#cmd-fg}

Background 또는 정지된 작업을 현재 터미널의 Foreground로 가져온다.

```bash
# 현재 Shell에 Job이 있는 경우
jobs
fg %1
```

필요하면 Ctrl-C로 실습 작업을 종료한다. `fg`와 `bg`는 대화형 Job Control에 의존한다.

**동작 원리와 활용**

Job을 Foreground로 이동하고 Shell이 종료 또는 정지를 기다리도록 한다. PID 대신 `%1`과 같은 Job 지정자를 사용하는 것이 일반적이다.

```bash
sleep 5 &
jobs
fg %+
```

sleep이 끝날 때까지 프롬프트 반환을 기다린다. 대화형 터미널에서 확인한다.

### wait — 자식 작업의 종료 대기 {#cmd-wait}

여러 분석을 Background에서 시작한 후 완료를 확인하고 다음 단계로 넘어갈 때 활용한다. Bash의 `wait PID`는 지정한 자식 작업의 종료 상태를 반환한다.

```bash
( exit 7 ) &
worker=$!
wait "$worker"
printf '%s\n' "$?"
```

```text
7
```

`wait`는 임의의 다른 사용자 프로세스를 기다리는 도구가 아니다. 여러 작업의 실패 상태를 각각 기록하는 것이 재현 가능한 Pipeline에 중요하다.

### nohup — 연결 종료에 따른 SIGHUP 무시 {#cmd-nohup}

`nohup`은 실행할 프로그램이 SIGHUP을 무시하도록 설정한다. 자동으로 Background 실행을 수행하지 않으므로 필요하면 `&`를 함께 사용한다.

```bash
nohup bash -c 'sleep 1; printf "%s\n" done' > run.log 2>&1 &
worker=$!
wait "$worker"
cat run.log
```

```text
done
```

터미널 연결 종료 이후의 실행 지속은 서비스 정책, 세션 관리자, HPC Scheduler 등에 따라 달라질 수 있다. 장기 실행 관리에는 `tmux`, `screen`, systemd 또는 HPC Scheduler가 더 적합할 수 있다.

## 시스템 자원 관찰

### free — 메모리 사용량 조회 {#cmd-free}

`free`는 시스템의 메모리와 Swap 사용량을 표시한다. Linux는 사용 가능한 메모리를 파일 캐시에도 적극 활용하므로 free 값이 작다고 곧바로 메모리 부족을 의미하지 않는다. `available`은 새로운 프로그램을 시작할 때 Swap 없이 활용할 수 있을 것으로 추정되는 메모리의 양이다.

```bash
free -h
```

`-h`는 사람이 읽기 쉬운 단위를 사용한다. 컨테이너 내부에서는 시스템 전체 통계가 자원 제한을 그대로 반영하지 않을 수 있으므로 cgroup 제한도 별도로 확인한다.

### vmstat — 프로세스와 메모리 및 CPU 통계 {#cmd-vmstat}

`vmstat`은 실행 대기 중인 프로세스, 메모리, Swap, 블록 I/O 및 CPU 통계를 함께 보여준다. 첫 보고서는 부팅 이후 평균을 포함하며 이후 보고서는 지정한 간격의 변화를 나타낸다.

```bash
vmstat 1 3
```

`r`은 실행 가능한 작업, `si`와 `so`는 Swap 입출력, `us`와 `sy`는 사용자 및 Kernel CPU 시간 비율, `wa`는 I/O 대기 관련 CPU 시간 비율을 나타낸다. 단일 수치만으로 병목을 확정하지 않는다. 공식 자료: https://man7.org/linux/man-pages/man5/proc.5.html 및 각 도구의 `man` 페이지.
