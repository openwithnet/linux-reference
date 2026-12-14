## 실행 우선순위와 CPU 배치

CPU가 부족할 때 여러 실행 가능한 스레드는 CPU 시간을 나누어 사용한다. 일반 스케줄링 정책에서 nice 값은 상대적인 CPU 배분에 영향을 주지만 실행 시간이나 응답 지연을 보장하지 않는다. CPU affinity는 실행 가능한 CPU의 집합을 제한하는 별도의 기능이다. I/O 우선순위도 CPU 우선순위와 구별된다.

![그림. CPU 우선순위, affinity 및 I/O의 차이](assets/resource-flow.png){width=94%}

| 명령어 | 제어 대상 | 적용 시점 |
|---|---|---|
| `nice` | CPU 스케줄링 nice 값 | 실행 시작 |
| `renice` | 기존 작업의 nice 값 | 실행 중 |
| `ionice` | I/O 스케줄링 우선순위 | 시작 또는 실행 중 |
| `taskset` | CPU affinity | 시작 또는 실행 중 |

### nice — CPU 우선순위를 조정하여 실행 {#cmd-nice}

```bash
nice -n 5 sh -c 'ps -o ni= -p $$'
```

현재 nice 값에 5를 더하여 실행한다. 일반적인 초기 값 0에서는 5가 출력된다. nice 값이 클수록 일반 스케줄링에서 상대적으로 낮은 우선순위를 의미한다. 일반 사용자가 우선순위를 높이는 데에는 제한이 있다. 장시간 분석을 실행하면서 다른 작업에 CPU를 양보하고 싶을 때 활용한다.

**실무 활용:** `nice -n 10 python3 analysis.py`는 분석 프로그램의 상대적인 CPU 우선순위를 낮춰 실행한다. 이미 CPU가 유휴 상태라면 실행 시간이 달라지지 않을 수 있다. `ps -o pid,ni,comm -p PID`로 실제 값을 확인한다. nice는 CPU 사용량 상한이나 메모리 제한이 아니다.

### renice — 실행 중인 프로세스의 nice 값 변경 {#cmd-renice}

```bash
sleep 30 &
p=$!
renice -n 10 -p "$p"
ps -o ni= -p "$p"
kill "$p"
wait "$p" 2>/dev/null || :
```

자신이 생성한 테스트 프로세스의 nice 값을 10으로 변경한다. util-linux renice의 기본 해석은 절대값이다. 이미 우선순위가 낮은 프로세스를 더 높은 우선순위로 바꾸는 작업은 권한에 따라 실패할 수 있다.

**주요 옵션:** `-p`는 PID, `-g`는 프로세스 그룹, `-u`는 사용자를 대상으로 한다. 대상 범위를 넓히면 여러 프로세스가 영향을 받으므로 일반적으로 특정 PID를 먼저 확인한다. 실행 중인 작업에 적용한다는 점에서 nice와 다르다.

### ionice — I/O 우선순위 조회 및 설정 {#cmd-ionice}

```bash
ionice -p $$
ionice -c 3 sh -c 'echo background-io'
```

첫 번째 명령은 현재 Shell의 I/O 클래스와 우선순위를 조회한다. 두 번째 명령은 idle I/O 클래스로 간단한 작업을 실행한다. 실제 I/O 성능은 블록 장치와 스케줄러, cgroup 및 작업 특성에 따라 달라지며 이 예제는 성능 개선을 검증하는 것이 아니다.

**클래스 비교:** `-c 2`는 best-effort, `-c 3`은 idle 클래스이다. best-effort의 `-n`은 0~7이며 작은 값이 높은 우선순위를 뜻한다. 실시간 클래스는 다른 작업에 영향을 미칠 수 있어 일반 연구 작업에 기본값으로 권하지 않는다. `ionice` 설정과 실제 장치 처리량은 별개의 관찰 대상이다.

### taskset — CPU affinity 조회 및 설정 {#cmd-taskset}

```bash
taskset -pc $$
```

현재 Shell이 실행될 수 있는 CPU 번호의 목록을 확인한다. `taskset -c CPU_LIST COMMAND`는 지정된 CPU 집합에서 새 명령을 시작한다. 허용된 CPU 번호는 시스템과 cgroup 설정에 따라 달라지므로 무조건 CPU 0을 지정하지 않는다. affinity는 CPU 독점 예약을 의미하지 않는다.

**실행 예제:** 현재 허용된 CPU 목록에서 첫 번째 번호를 선택하여 새 프로세스를 실행한다.

```bash
allowed=$(taskset -pc $$ | sed 's/.*: //')
first=${allowed%%[-,]*}
taskset -c "$first" sh -c 'taskset -pc $$'
```

출력된 affinity 목록은 선택한 번호 하나이다. 스레드 수나 물리 코어 수를 뜻하지 않으며 CPU 자원을 독점하지 않는다.

### killall — 이름으로 Signal 전달 {#cmd-killall}

```bash
killall -l
```

Linux psmisc의 killall은 이름에 일치하는 프로세스에 Signal을 전달한다. 여러 프로세스가 동시에 대상이 될 수 있으므로 `pgrep -x NAME`으로 범위를 먼저 확인한다. 다른 Unix 계열에서는 의미가 다를 수 있다. 실제 종료 예제 대신 지원하는 Signal 목록을 조회한다. 특정 PID를 정확하게 알고 있다면 `kill PID`가 더 분명하다.

## 장시간 실행과 터미널 세션

| 도구 | 주된 기능 | 다시 접속하여 화면 확인 |
|---|---|---|
| `nohup` | SIGHUP 무시 | 직접 지원하지 않음 |
| `disown` | Bash Job 관리 및 HUP 처리 변경 | 지원하지 않음 |
| `tmux` | 독립적인 터미널 세션 | 가능 |
| `screen` | 독립적인 터미널 세션 | 가능 |

어떤 도구도 재부팅이나 관리자 정책에 의한 종료까지 방지하지는 않는다. HPC에서는 스케줄러를 이용해야 하는 경우가 많다.

### disown — Bash Job 목록에서 분리 {#cmd-disown}

```bash
sleep 30 &
p=$!
disown %+
jobs
kill "$p"
```

최근 Job을 Bash의 관리 목록에서 제거한다. `disown -h`는 목록에서 제거하지 않고 Shell이 SIGHUP을 전달하지 않도록 표시한다. 표준 입출력의 연결을 자동으로 변경하지는 않는다. 별도의 로그 파일이 필요하면 실행 시 Redirection을 지정한다.

**Shell Job 관리에서 분리**

disown은 실행 중인 프로세스를 종료하는 명령이 아니다. Bash의 작업 목록과 SIGHUP 처리에 영향을 준다.

```bash
sleep 5 &
jobs -l
disown %1
```

별도의 깨끗한 대화형 Bash에서 첫 Job이 %1인 경우를 가정한다. 기존 Job이 있다면 번호를 먼저 확인한다. 장시간 작업에서는 로그 및 입력 스트림 처리도 고려한다.

### tmux — 터미널 세션 관리 {#cmd-tmux}

```bash
tmux new-session -s analysis
```

대화형 세션에서 분석을 실행하고 Ctrl-b 다음 d로 분리한다. 이후 `tmux attach -t analysis`로 다시 연결한다. `tmux ls`는 세션 목록을 보여준다. Ubuntu에서는 tmux 패키지가 필요할 수 있다. 세션 안에서 프로그램을 정상 종료한 뒤 필요 없는 세션을 정리한다.

**활용 및 해석**

세션은 여러 창(Window)을 포함할 수 있고 창은 여러 Pane으로 나눌 수 있다. 기본 Prefix는 Ctrl-b이다. Ctrl-b 다음 c는 새 창, %는 좌우 분할, 큰따옴표 키는 상하 분할이다. 분리(Detach)는 작업을 종료하지 않는다. 서버 재부팅이나 강제 종료까지 견디는 것은 아니므로 계산 결과는 파일에 저장한다.

### screen — 터미널 세션 유지 {#cmd-screen}

```bash
screen -S analysis
```

Ctrl-a 다음 d로 세션을 분리하고 `screen -r analysis`로 복귀한다. `screen -ls`는 세션 목록을 조회한다. tmux와 유사하지만 조작 키와 설정 형식이 다르다. 실제 원격 연결 종료 및 재접속 검증은 별도 환경에서 수행해야 한다.

**활용 및 해석**

기존 세션과 이름이 겹치지 않도록 `screen -ls`로 먼저 확인한다. 세션 안에서 `exit`하면 해당 Shell이 종료된다. 분리와 종료는 다른 동작이다. HPC에서는 screen 자체가 배치 시스템의 자원 할당을 대신하지 않는다.

## 시스템 자원의 관찰

메모리는 프로세스의 가상 주소 공간과 실제 RAM 사용량을 구분해야 한다. RSS는 현재 RAM에 상주하는 페이지 크기의 지표이며 공유 페이지가 여러 프로세스에서 중복 집계될 수 있다. Linux의 available memory는 새 작업에 사용할 수 있을 것으로 추정하는 메모리 양이다. CPU 사용률, 메모리 압박, 디스크 지연을 함께 관찰해야 병목을 판단할 수 있다.

| 명령어 | 주요 관찰 대상 | 사용 목적 |
|---|---|---|
| `htop` | CPU, 메모리, 프로세스 | 대화형 관찰 |
| `iostat` | CPU 및 블록 장치 통계 | 저장장치 병목 조사 |
| `pidstat` | 프로세스별 자원 통계 | 특정 작업의 변화 관찰 |
| `pmap` | 프로세스 주소 공간 | 메모리 매핑 확인 |
| `lsof` | 열린 파일과 소켓 | 파일 및 연결 사용 주체 확인 |
| `uptime` | 가동 시간과 load average | 전체 부하의 맥락 파악 |

### htop — 대화형 프로세스 관찰 {#cmd-htop}

```bash
htop
```

CPU별 사용량, 메모리, 프로세스 목록을 대화형 화면으로 확인한다. F6은 정렬 기준 선택, F10은 종료에 일반적으로 사용된다. 프로세스 종료 기능도 있으므로 선택된 대상을 확인한다. 설치가 필요한 경우가 있으며 화면 구성은 버전에 따라 다르다.

**CPU와 메모리 화면의 해석**

대화형 프로세스 화면에서 CPU 사용률, 메모리, 프로세스 상태를 반복 관찰한다. 시스템 전체의 부하와 개별 프로세스의 사용량을 구별한다.

```bash
htop
```

일반적으로 F6으로 정렬 기준을 선택하고 q로 종료할 수 있다. 버전별 키 차이가 있을 수 있다. 프로세스 종료 메뉴는 조회와 달리 시스템 상태를 변경한다.

### iostat — CPU 및 저장장치 통계 {#cmd-iostat}

```bash
iostat -xz 1 3
```

1초 간격으로 세 번 보고한다. 첫 보고는 일반적으로 부팅 이후의 누적 통계이므로 이후 보고와 구분한다. `-x`는 확장 장치 통계, `-z`는 활동 없는 장치 생략이다. await는 요청 처리 시간의 지표이며 %util만으로 병렬 처리 장치의 포화 여부를 단정하지 않는다. sysstat 패키지가 필요할 수 있다.

**결과 읽기:** `r/s`, `w/s`는 초당 읽기·쓰기 요청 수, `rkB/s`, `wkB/s`는 전송량의 지표이다. `await`에는 대기 시간과 서비스 시간이 포함된다. `aqu-sz`는 평균 요청 큐 길이이다. `iostat -y -xz 1 3`은 부팅 이후 첫 누적 보고를 생략한다. 장치 유형과 작업 패턴을 함께 고려하고 단일 수치만으로 병목을 확정하지 않는다.

### pidstat — 프로세스별 자원 통계 {#cmd-pidstat}

```bash
pidstat -u -r -d -p $$ 1 3
```

현재 Shell의 CPU, 메모리, I/O 관련 통계를 1초 간격으로 관찰한다. 실제 분석 프로그램의 PID를 지정하면 시간에 따른 부하 변화를 파악할 수 있다. 권한이나 커널 기능에 따라 일부 통계는 제공되지 않을 수 있다.

**결과 읽기:** `-u`는 CPU, `-r`은 메모리 및 페이지 오류, `-d`는 I/O 통계이다. CPU 사용률이 낮으면서 I/O가 높다면 데이터 공급을 조사할 단서가 된다. major fault는 디스크 접근을 수반하는 페이지 오류의 지표이지만 모든 디스크 I/O를 의미하지 않는다. `-t`로 스레드별 통계를 조사할 수 있다.

### lsof — 열린 파일 및 소켓 확인 {#cmd-lsof}

```bash
lsof -p $$
```

현재 Shell의 열린 파일 등을 조회한다. Linux에서는 소켓도 파일 디스크립터로 표현된다. `lsof +L1`은 링크 수가 1 미만인 열린 파일을 조사할 때 유용하다. 삭제한 파일이 프로세스에 의해 계속 열려 있어 공간이 회수되지 않는 상황에서 `df`와 `du`의 차이를 분석하는 단서가 된다. 다른 사용자의 정보는 권한에 의해 제한된다.

### pmap — 프로세스의 메모리 매핑 {#cmd-pmap}

```bash
pmap -x $$
```

주소 공간의 매핑과 크기, RSS 등을 확인한다. 가상 매핑 크기와 실제 물리 메모리 소비량은 같은 의미가 아니다. 공유 메모리까지 고려한 분석에는 `/proc/PID/smaps`의 PSS 등의 지표가 도움이 된다. 다른 프로세스의 접근은 제한될 수 있다.

**실무 활용:** `pmap -x PID`의 Kbytes, RSS, Dirty 열은 각각 매핑 크기, 상주 메모리, 변경된 페이지에 관한 정보를 제공한다. 출력 형식은 구현에 따라 다르다. Python 프로세스에서 큰 가상 매핑이 발견되어도 그 전체가 RAM을 점유한다고 결론 내리지 않는다. `ps`, `free`, `/proc/PID/smaps_rollup`과 함께 조사한다.

### uptime — 가동 시간과 시스템 부하 {#cmd-uptime}

```bash
uptime
```

시스템 가동 시간과 1분, 5분, 15분 load average 등을 표시한다. Linux load average는 실행 가능한 작업 및 인터럽트 불가능한 대기 상태의 작업 수를 반영한다. CPU 사용률의 백분율이 아니므로 논리 CPU 수와 I/O 대기를 함께 고려한다.

**해석 예:** 논리 CPU가 8개인 시스템에서 load average가 8이라고 해서 CPU 사용률이 정확히 100%라는 뜻은 아니다. CPU 실행 대기 외에도 인터럽트 불가능한 대기가 포함된다. `nproc`, `vmstat 1 3`, `top`을 함께 사용하여 현재 부하의 원인을 구분한다.

## 참고자료

- Linux man-pages (https://man7.org/linux/man-pages/): sched(7), signal(7), proc(5), proc_pid_smaps(5)를 통해 스케줄링, Signal, 메모리 지표의 기반을 이해한다.
- GNU Coreutils 매뉴얼: nice와 nohup의 동작 및 옵션을 확인한다.
- Bash Reference Manual: Job Control과 disown의 정확한 의미를 확인한다.
- Linux Pocket Guide 4th ed., Chapter 3 및 Linux Programming by Example, Chapters 9–10: 프로세스 관찰 및 제어의 배경을 심화할 때 참고한다.


## 실행 비용과 자원 제한

시간 측정, 자원 제한, 성능 카운터는 서로 다른 관찰 수단이다. 제한을 설정하기 전 현재 값과 단위를 확인한다.

| 명령어 | 역할 |
|---|---|
| `time` | 명령 실행 시간 측정 |
| `pidof` | 프로그램 이름으로 PID 조회 |
| `ulimit` | Shell과 자식 프로세스의 자원 제한 조회 |
| `prlimit` | 프로세스 자원 제한 조회 및 설정 |
| `perf` | Kernel 성능 이벤트 관찰 |
| `stress-ng` | 제한된 시스템 부하 실험 |
| `nvtop` | GPU 자원의 대화형 관찰 |

### time — 명령 실행 시간 측정 {#cmd-time}

Bash의 time은 Pipeline 전체의 시간을 측정할 수 있다. real은 경과 시간, user와 sys는 CPU 사용 시간이다. 외부 /usr/bin/time은 별도 옵션을 제공한다.

**예제**

```bash
time sleep 0.1
```

경과 시간과 CPU 시간이 출력된다. 출력 형식과 수치는 환경마다 달라지며 대기 시간도 real에 포함된다.

**경과 시간과 CPU 시간**

real은 벽시계 경과 시간, user와 sys는 각각 사용자 영역과 커널 영역에서 소비한 CPU 시간을 의미한다.

```bash
time sleep 1
```

real은 약 1초이고 CPU 시간은 매우 작다. 병렬 프로그램의 CPU 시간 합은 경과 시간보다 클 수 있다. Bash 예약어 time과 외부 /usr/bin/time의 옵션은 다르다.

### pidof — 프로그램 이름으로 PID 조회 {#cmd-pidof}

실행 중인 프로그램 이름으로 PID를 찾는다. pgrep은 패턴과 추가 조건을 제공한다.

**예제**

```bash
pidof bash
```

실행 중인 Bash의 PID가 표시될 수 있다. 존재하지 않으면 실패 상태를 반환할 수 있으며 PID는 매번 바뀐다.

**동작 원리와 활용**

프로그램 이름에 대응하는 PID를 찾는다. 하나의 이름에 여러 PID가 대응할 수 있다. 조건 검색에는 pgrep, 상세 상태 확인에는 ps를 사용한다.

```bash
pidof bash
```

실행 중인 Bash가 있다면 하나 이상의 PID가 출력된다. 결과 없음도 가능하다.

### ulimit — Shell과 자식 프로세스의 자원 제한 조회 {#cmd-ulimit}

Bash 내장 명령이다. -a는 제한 목록, -n은 열린 파일 수 제한, -S와 -H는 soft/hard 제한을 구분한다.

**예제**

```bash
ulimit -Sn; ulimit -Hn
```

현재 Shell의 열린 파일 수 제한을 표시한다. 제한 변경은 이후 자식 프로세스에도 영향을 줄 수 있다.

**Soft limit와 Hard limit:** soft limit는 현재 적용되는 제한이고 hard limit는 일반 사용자가 soft limit를 높일 수 있는 상한이다. `ulimit -Sn`과 `ulimit -Hn`으로 열린 파일 수 제한을 비교한다. 아래 예제는 부모 Shell에 영향을 주지 않는 Subshell에서 현재 제한만 조회한다.

```bash
(ulimit -Sn; ulimit -Hn)
```

많은 파일을 동시에 처리하는 분석 프로그램에서 Too many open files 오류가 발생하면 이 제한과 실제 열린 파일 수를 함께 조사한다.

### prlimit — 프로세스 자원 제한 조회 및 설정 {#cmd-prlimit}

PID로 지정한 프로세스의 자원 제한을 확인한다. ulimit과 달리 다른 프로세스도 권한 범위에서 조사할 수 있다.

**예제**

```bash
prlimit --pid $$ --nofile
```

현재 Bash의 파일 Descriptor 제한을 표시한다. 변경은 권한과 hard limit의 제약을 받는다.

**ulimit과 비교:** ulimit은 현재 Shell 및 이후 자식의 실행 환경을 관리하는 내장 명령이고 prlimit은 특정 프로세스의 제한을 조회하거나 권한이 허용되는 범위에서 변경하는 외부 도구이다. `prlimit --pid $$ --nofile`은 현재 Shell의 열린 파일 수 제한을 조회한다. 다른 사용자 프로세스의 제한 변경은 권한이 필요하다.

### perf — Kernel 성능 이벤트 관찰 {#cmd-perf}

CPU 이벤트, 실행 시간 등의 성능 정보를 측정한다. stat은 집계, record는 프로파일 데이터 수집이다.

**예제**

```bash
perf stat -- sleep 0.1
```

실행 비용 통계가 표시될 수 있다. Kernel 설정 및 권한으로 제한될 수 있으며 작은 실행의 수치는 안정적인 Benchmark가 아니다.

**실행 성능의 측정**

perf stat은 실행 시간과 하드웨어 또는 소프트웨어 이벤트의 집계를 제공한다. 사용 가능한 이벤트는 CPU, 커널 설정 및 권한에 의존한다.

```bash
perf stat -e task-clock,context-switches -- sleep 0.1
```

실행 환경이 허용하면 task-clock과 context-switches가 표시된다. 권한 오류는 프로그램 자체의 성능 결함을 의미하지 않는다.

### stress-ng — 제한된 시스템 부하 실험 {#cmd-stress-ng}

시스템의 자원 사용 실험에 이용한다. 실제 서비스나 공동 연구 서버에서 실행하면 다른 작업에 영향을 준다.

**예제**

```bash
stress-ng --help
```

지원되는 부하 유형과 제한 옵션을 확인한다. 실제 부하 테스트는 전용 VM에서만 별도 승인 및 종료 조건을 갖추어 수행한다.

### nvtop — GPU 자원의 대화형 관찰 {#cmd-nvtop}

지원되는 GPU의 사용률과 메모리 및 프로세스를 표시하는 대화형 모니터이다. nvidia-smi의 순간 조회와 상호 보완적이다.

**예제**

```bash
nvtop --help
```

지원 옵션을 확인한다. GPU 드라이버 및 지원 Backend에 따라 실제 지표가 다르다.

**동작 원리와 활용**

GPU와 프로세스 상태를 대화형으로 관찰한다. 지원 GPU와 드라이버에 따라 표시 항목이 다르다. 메모리 점유량과 연산 사용률을 구분한다.

```bash
nvtop
```

지원 GPU 환경에서 화면을 열어 장치별 사용률을 관찰한다. 현재 환경에서는 검증 보류이다.

## 시스템 및 계산 자원 조회

CPU의 하드웨어 토폴로지와 현재 프로세스가 사용할 수 있는 CPU 수는 다를 수 있다. 가상 머신, CPU affinity와 cgroup 제한을 함께 고려한다. 장치 목록 조회와 장치 상태 변경은 구별한다.

| 명령어 | 역할 |
|---|---|
| `lscpu` | CPU 구조 및 토폴로지 조회 |
| `nproc` | 현재 프로세스에 가용한 처리 장치 수 조회 |
| `mpstat` | CPU별 사용률 관찰 |
| `uname` | Kernel 및 시스템 식별 |
| `hostnamectl` | 시스템 호스트 이름과 정보 조회 |
| `lspci` | PCI 장치 조회 |
| `lsusb` | USB 장치 조회 |
| `lshw` | 하드웨어 구성 조사 |
| `dmidecode` | SMBIOS 정보 조회 |
| `sleep` | 일정 시간 대기 |
| `watch` | 명령을 반복 실행하여 관찰 |
| `timeout` | 명령 실행 시간 제한 |

### lscpu — CPU 구조 및 토폴로지 조회 {#cmd-lscpu}

CPU 아키텍처, 논리 CPU, 코어, 소켓, NUMA 정보를 요약한다. 가상 환경에서 노출되는 토폴로지는 물리 호스트와 다를 수 있다.

**예제**

```bash
lscpu
```

Architecture, CPU(s), Thread(s) per core 등의 정보가 표시된다.

**출력 해석:** CPU(s), Core(s) per socket, Thread(s) per core, Socket(s), NUMA node(s)는 서로 다른 정보를 나타낸다. `lscpu -e=CPU,CORE,SOCKET,NODE,ONLINE`으로 논리 CPU와 코어의 관계를 확인한다. 가상 머신에서는 호스트의 물리 구조가 그대로 노출되지 않을 수 있다.

### nproc — 현재 프로세스에 가용한 처리 장치 수 조회 {#cmd-nproc}

실행 환경에서 이용 가능한 처리 장치 수를 반환한다. 물리 코어 수 또는 실제 최적 병렬 작업 수와 동일하지 않을 수 있다.

**예제**

```bash
nproc
```

환경에 따라 달라지는 정수를 출력한다. `nproc --all`과 비교할 수 있다.

**실무 활용:** `nproc`은 현재 프로세스에 가용한 처리 장치 수를 파악하는 데 유용하다. `nproc --all`은 설치된 처리 장치 수를 나타내며 실제 사용 가능 수와 다를 수 있다. `make -j "$(nproc)"`처럼 병렬 빌드에 사용할 수 있지만 메모리 부족이나 공유 서버 정책을 고려하여 작업 수를 줄일 필요가 있다.

### mpstat — CPU별 사용률 관찰 {#cmd-mpstat}

sysstat 도구로 CPU별 시간 사용량을 표본 간격에 따라 표시한다.

**예제**

```bash
mpstat -P ALL 1 2
```

CPU별 통계를 1초 간격으로 두 번 조사한다. %iowait는 개별 프로그램의 디스크 지연 시간과 같지 않다.

**CPU별 부하 분포**

시스템 평균 사용률이 낮더라도 특정 CPU에 작업이 집중될 수 있다. -P ALL은 CPU별 통계를 표시한다.

```bash
mpstat -P ALL 1 2
```

1초 간격의 두 표본을 확인한다. %idle과 %iowait는 서로 다른 상태이며 단일 표본만으로 병목을 단정하지 않는다.

### uname — Kernel 및 시스템 식별 {#cmd-uname}

Kernel 이름, 릴리스, 머신 아키텍처 등을 조회한다. 배포판 버전은 /etc/os-release에서 확인한다.

**예제**

```bash
uname -sr
```

Kernel 이름 및 릴리스가 출력된다.

### hostnamectl — 시스템 호스트 이름과 정보 조회 {#cmd-hostnamectl}

systemd 환경에서 호스트 이름과 시스템 정보를 조회하거나 변경한다. 여기서는 조회만 한다.

**예제**

```bash
hostnamectl status
```

systemd 및 관련 서비스가 필요하다. 컨테이너나 일부 WSL 환경에서는 동작하지 않을 수 있다.

### lspci — PCI 장치 조회 {#cmd-lspci}

PCI 버스에 연결된 장치의 식별 정보를 표시한다. GPU와 NIC의 종류를 조사하는 데 유용하다.

**예제**

```bash
lspci -nn
```

장치명 및 숫자 Vendor/Device ID가 표시된다. 가상 환경의 장치 목록은 제한될 수 있다.

### lsusb — USB 장치 조회 {#cmd-lsusb}

USB 버스와 장치 식별자를 표시한다. 장치가 표시된다고 응용 프로그램에서 접근할 권한까지 보장되는 것은 아니다.

**예제**

```bash
lsusb
```

Bus, Device 및 ID 등의 정보가 표시된다.

### lshw — 하드웨어 구성 조사 {#cmd-lshw}

CPU, 메모리, 장치 정보를 계층적으로 조사한다. 권한 및 플랫폼에 따라 일부 정보가 제한된다.

**예제**

```bash
lshw -short
```

요약 장치 목록을 표시한다. 상세 출력의 일련번호 등은 공개하지 않는다.

### dmidecode — SMBIOS 정보 조회 {#cmd-dmidecode}

펌웨어가 제공하는 시스템 및 메모리 정보를 조사한다. 일반적으로 관리자 권한이 필요하며 가상 환경에서는 정보가 다를 수 있다.

**예제**

```bash
dmidecode --help
```

사용 가능한 조회 옵션을 확인한다. 실제 펌웨어 정보 읽기는 별도 환경에서 수행한다.

**동작 원리와 활용**

SMBIOS가 제공하는 하드웨어 정보를 읽는다. 운영체제가 실제로 이용 가능한 자원과 펌웨어의 기록이 다를 수 있다. 일반적으로 관리자 권한이 필요하다.

```bash
sudo dmidecode -t memory
```

허가된 장비에서 메모리 장치 정보를 조회한다. 일련번호 등이 포함될 수 있으므로 공개 전 검토한다.

### sleep — 일정 시간 대기 {#cmd-sleep}

다음 작업을 일정 시간 지연한다. 작업이 완료될 때까지 기다리는 wait와 다르다.

**예제**

```bash
sleep 0.1
```

GNU 구현에서 약 0.1초 뒤 종료한다. 정밀한 실시간 제어용 타이머는 아니다.

### watch — 명령을 반복 실행하여 관찰 {#cmd-watch}

같은 명령을 일정 간격으로 다시 실행하고 화면을 갱신한다. 상태를 변경하는 명령을 반복하지 않도록 한다.

**예제**

```bash
watch -n 2 free -h
```

2초마다 메모리 상태를 관찰한다. Ctrl-C로 종료한다.

**반복 관찰과 로그의 차이**

watch는 명령의 결과를 주기적으로 새 화면에 표시한다. 실행 기록을 파일에 누적하는 도구는 아니다.

```bash
watch -n 2 free -h
```

2초 간격으로 메모리 상태를 갱신하며 Ctrl+C로 종료한다. 반복 실행하는 명령은 조회 전용으로 선택하는 것이 안전하다.

### timeout — 명령 실행 시간 제한 {#cmd-timeout}

일정 시간이 지나면 기본적으로 TERM Signal을 전달한다. 프로그램이 Signal을 처리하는 방식에 따라 종료가 지연될 수 있다.

**예제**

```bash
timeout 0.1 sleep 2
```

일반적인 GNU 환경에서 시간 제한 상태 124로 종료한다. `-k`는 추가 유예 후 강제 종료를 설정한다.

**참고자료**

https://man7.org/linux/man-pages/ — 해당 도구의 구현 및 설치 버전에 맞는 매뉴얼과 함께 확인한다.

