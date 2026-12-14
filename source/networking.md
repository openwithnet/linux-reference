# Part VI. 네트워크 및 원격 컴퓨팅

## 네트워크를 이해하는 지도

Linux의 네트워크 기능은 하나의 명령어가 제공하는 것이 아니다. 프로그램은 Socket을 통해 Kernel의 통신 기능을 사용하고, Kernel은 IP 주소와 경로를 선택하며 네트워크 인터페이스를 통해 데이터를 전달한다. DNS는 이름을 주소로 해석하는 별도의 서비스이다. 예를 들어 SSH 서버 접속에 실패했다면 이름 해석, 경로, TCP 연결, 서버 인증, 사용자 인증을 구분하여 조사해야 한다. ping 성공이 SSH 성공을 보장하지 않는 이유도 여기에 있다.

![그림. Linux 네트워크 구성요소와 명령어](assets/network-relationships.png){width=94%}

| 관찰 대상 | 도구 | 확인할 질문 |
|---|---|---|
| 인터페이스 및 주소 | `ip` | 주소가 할당되어 있는가? |
| 경로 | `ip route` | 어떤 경로가 선택되는가? |
| Socket | `ss` | 어떤 포트가 대기 또는 연결 중인가? |
| 도달 가능성 | `ping`, `traceroute`, `mtr` | 상대 또는 중간 경로에서 응답하는가? |
| 이름 해석 | `getent`, `dig`, `host`, `nslookup` | 이름이 어떻게 해석되는가? |
| 응용 프로토콜 | `curl`, `wget`, `ssh` | 실제 서비스가 정상 동작하는가? |

## 주소, 인터페이스 및 연결 상태

### ip — 인터페이스, 주소 및 경로 조회 {#cmd-ip}

`ip`는 iproute2의 핵심 도구로 Kernel의 네트워크 설정을 관찰하고 변경한다. 주소, 링크, 경로는 서로 다른 객체이다. 일반 사용자는 조회부터 익히는 것이 좋다.

```bash
ip -br addr
ip link show
ip route show
ip route get 192.0.2.1
```

`-br`은 간결한 표시 형식이다. 마지막 명령은 문서용 IP 주소에 대해 Kernel이 어떤 경로를 선택하는지 조회하며 패킷을 직접 전송하는 명령이 아니다. 기본 경로가 없으면 실패할 수 있다. 주소 추가나 삭제, 링크 상태 변경은 관리자 권한과 네트워크 중단 가능성을 수반한다. 원격 서버에서는 특히 주의한다.

### ss — Socket 및 포트 상태 조사 {#cmd-ss}

`ss`는 프로세스가 사용하는 Socket을 관찰하는 도구이다. `ip`가 네트워크 자체의 설정을 보여주는 데 비해 `ss`는 통신 종단점의 상태를 보여준다.

```bash
ss -ltn
ss -tan
ss -lun
```

| 옵션 | 의미 |
|---|---|
| `-l` | 대기 중인 Socket |
| `-t`, `-u` | TCP, UDP |
| `-n` | 이름 변환 없이 숫자로 표시 |
| `-p` | 관련 프로세스 표시(권한에 따라 제한) |
| `-a` | 모든 해당 Socket |

`LISTEN`은 연결을 기다리는 TCP Socket을 뜻한다. `ESTAB`는 연결된 상태이다. `127.0.0.1`에만 바인딩한 서버는 다른 컴퓨터에서 직접 접속할 수 없다. 포트가 대기 중이라 해도 방화벽이나 인증 문제까지 해결된 것은 아니다.

### hostname — 호스트 이름 확인 {#cmd-hostname}

```bash
hostname
```

현재 시스템의 호스트 이름을 확인한다. 호스트 이름이 곧 DNS에서 해석 가능한 이름이라는 뜻은 아니다. `hostname -f`는 시스템의 이름 해석 설정에 의존한다. systemd 시스템의 지속적인 이름 설정에는 `hostnamectl`을 사용하기도 한다.

## 네트워크 장애 진단

### ping — ICMP 응답으로 도달 가능성 조사 {#cmd-ping}

```bash
ping -c 3 127.0.0.1
```

자신의 Loopback 인터페이스에 세 번 요청한다. `-c`는 횟수를 제한한다. 원격 주소에 대한 요청이 실패해도 방화벽이 ICMP를 차단하는 경우가 있으므로 서버가 꺼졌다고 단정할 수 없다. RTT는 왕복 지연이며 응용 프로그램 처리 시간을 의미하지 않는다.

**도달성과 서비스 상태의 차이**

ICMP Echo 응답을 이용하여 IP 수준의 도달성과 왕복 시간을 관찰한다. HTTP나 SSH 서비스의 성공 여부를 직접 검사하지 않는다.

```bash
ping -c 3 127.0.0.1
```

루프백 응답을 관찰한다. 권한 또는 ICMP 정책 때문에 실패할 수 있다. 외부 호스트에 대한 ping 실패만으로 서비스 중단이라고 판단하지 않는다.

### traceroute — 중간 경로 조사 {#cmd-traceroute}

```bash
traceroute -n -m 5 127.0.0.1
```

TTL을 단계적으로 변화시켜 경로상의 응답을 관찰한다. `-n`은 주소를 이름으로 변환하지 않고 `-m`은 최대 Hop 수를 제한한다. 중간의 `*`는 응답을 얻지 못했다는 뜻이며 해당 Router가 모든 트래픽을 차단한다는 뜻은 아니다. 실제 원격 경로는 방향과 시간에 따라 달라질 수 있다.

### mtr — 경로와 지연을 반복 관찰 {#cmd-mtr}

```bash
mtr -r -c 3 127.0.0.1
```

`traceroute`와 유사한 경로 관찰에 반복적인 지연 및 손실 통계를 결합한다. `-r`은 보고서 모드이다. 중간 Hop에서만 나타나는 손실률은 ICMP 응답 제한일 수 있으므로 목적지까지의 결과를 함께 해석한다.

## 이름 해석과 DNS

프로그램의 일반적인 이름 해석은 DNS뿐 아니라 `/etc/hosts` 등 시스템의 NSS 설정을 따를 수 있다. 따라서 DNS 질의 도구의 결과와 응용 프로그램이 사용하는 주소가 다를 수 있다.

| 명령어 | 특징 |
|---|---|
| `getent` | 시스템 이름 해석 경로 확인 |
| `dig` | DNS 질의와 응답 상세 조사 |
| `host` | 간결한 DNS 조회 |
| `nslookup` | DNS 조회 및 대화형 질의 |

### getent — 시스템 데이터베이스 조회 {#cmd-getent}

```bash
getent hosts localhost
getent ahosts localhost
```

첫 번째 명령은 hosts 데이터베이스를, 두 번째 명령은 주소 해석 결과를 조회한다. 시스템에 따라 IPv4 또는 IPv6 주소가 출력된다. `getent passwd USER`와 같이 계정 정보도 조회할 수 있다. `dig`와 달리 일반적인 시스템 이름 해석 경로를 조사할 때 유용하다.

`getent`는 NSS(Name Service Switch)의 설정을 따른다. 따라서 DNS뿐 아니라 `/etc/hosts` 등 시스템이 구성한 이름 해석 방법을 반영할 수 있다. `dig`는 DNS 자체를 조사할 때 선택한다.

```bash
getent hosts localhost
getent passwd "$(id -un)"
```

첫 명령은 로컬 이름 해석 결과, 두 번째는 현재 사용자의 등록 정보를 보여준다. 등록 정보와 실행 중인 프로세스의 자격 정보는 구분한다.

### dig — DNS 응답 상세 조회 {#cmd-dig}

```bash
dig example.org A
dig example.org AAAA +short
```

A는 IPv4 주소, AAAA는 IPv6 주소 레코드이다. `+short`는 간략한 결과를 제공한다. 상세 출력의 응답 상태, ANSWER SECTION, TTL을 함께 살펴본다. 외부 DNS 연결이 필요한 예제이며 실제 주소는 변할 수 있다.

**목적별 조회**

```bash
dig example.org A
dig example.org AAAA
dig +short example.org MX
```

A는 IPv4 주소, AAAA는 IPv6 주소, MX는 메일 교환 서버를 조회한다. `+short`는 간략한 결과만 출력하므로 장애 분석에서는 일반 출력의 status, ANSWER SECTION 및 SERVER를 함께 확인한다. DNS 응답이 존재하더라도 응용 서비스의 연결 성공을 보장하지 않는다. 외부 DNS 실습은 네트워크 환경에 의존한다.

### host — 간편한 DNS 조회 {#cmd-host}

```bash
host -t MX example.org
```

MX 레코드를 조회한다. A, AAAA 등 다른 레코드도 지정할 수 있다. DNS 응답이 없거나 해당 레코드가 없는 것은 서로 다른 상황이다.

**DNS 레코드 유형 지정**

DNS의 이름 해석은 주소뿐 아니라 메일 서버 등 다양한 레코드에 적용된다. host는 간결한 조회에 적합하다.

```bash
host -t A example.org
host -t MX example.org
```

실제 출력은 DNS 상태에 따라 달라진다. dig는 응답 상태와 TTL 등 더 상세한 분석에 유용하고 getent는 시스템 이름 해석 경로를 반영한다.

### nslookup — DNS 이름과 주소 조회 {#cmd-nslookup}

```bash
nslookup example.org
```

이름에 대한 DNS 응답을 확인한다. 인수 없이 실행하면 대화형 모드로 들어갈 수 있다. DNS 응답의 세부 분석에는 `dig`가 더 편리한 경우가 많다.

**대화형 및 단일 조회**

nslookup은 DNS 서버에 직접 질의하는 도구이다. /etc/hosts 등을 포함하는 시스템의 NSS 결과와 다를 수 있다.

```bash
nslookup -type=AAAA example.org
```

IPv6 주소 레코드를 조회한다. 레코드가 없는 것과 DNS 서버 오류를 구별해야 한다. 네트워크가 필요하므로 고정 출력을 가정하지 않는다.

## HTTP 요청과 데이터 다운로드

| 도구 | 적합한 작업 |
|---|---|
| `curl` | HTTP 요청 구성, API 호출, 헤더 및 응답 조사 |
| `wget` | 파일 다운로드 및 재개, 다운로드 중심 작업 |

### curl — URL 기반 데이터 전송 및 HTTP 요청 {#cmd-curl}

```bash
curl -fsS https://example.org/ -o page.html
curl -I https://example.org/
```

`-f`는 일반적으로 HTTP 오류 응답에서 실패 상태를 반환하게 하고, `-sS`는 진행 표시를 숨기되 오류를 표시한다. `-o`는 출력 파일명을 지정하고 `-I`는 HTTP HEAD 요청을 보낸다. HTTP 응답 코드와 Shell Exit Status는 다른 개념이다. `-L`은 Redirect를 따라간다. API 키를 명령어에 직접 적으면 Shell 기록 등에 남을 수 있으므로 주의한다. TLS 인증서 검증을 무조건 끄지 않는다.

공식 문서: <https://curl.se/docs/manpage.html> — 전송 옵션, HTTP 요청과 오류 처리의 정확한 동작을 확인할 수 있다.

**응답 본문과 HTTP 상태 분리**

```bash
curl -sS -o response.json -w '%{http_code}\n' https://example.org/
```

`-w`는 전송 후 상태 코드를 표시한다. 파일 이름이 `.json`이라고 응답 형식이 JSON으로 바뀌지는 않는다. 실제 API에서는 Content-Type을 확인하고 JSON이면 `jq` 등으로 구조를 검증한다. `--connect-timeout`은 연결 단계, `--max-time`은 전체 작업의 시간 제한을 설정한다. HTTP 오류와 네트워크 오류를 구별한다.

### wget — 원격 파일 다운로드 {#cmd-wget}

```bash
wget -O page.html https://example.org/
```

`-O`는 저장 파일명을 지정한다. `-c`는 서버가 지원하는 경우 중단된 다운로드의 재개에 이용할 수 있다. 기존 부분 파일이 동일한 원격 객체인지 확인해야 한다. 다운로드 완료 후 중요한 데이터는 제공자가 공개한 checksum과 대조한다.

**다운로드 대상과 저장 경로**

단일 파일 다운로드에는 curl과 wget 모두 사용할 수 있다. wget -O는 저장 파일을 명시한다. 자신이 실행한 로컬 HTTP 서버를 가정한다.

```bash
wget -O downloaded.txt http://127.0.0.1:8000/demo.txt
```

다운로드 결과는 서버 내용에 의존한다. -O는 지정 파일을 덮어쓸 수 있으므로 빈 실습 디렉터리를 사용한다. HTTPS 원격 전송에서는 인증서 검증을 유지한다.

## SSH 접속 및 원격 데이터 전송

SSH는 암호화된 통신과 서버 및 사용자 인증을 제공한다. 서버의 Host Key 검증과 사용자의 로그인 인증은 별개이다. 처음 접속할 때는 서버 관리자가 제공한 Fingerprint와 일치하는지 확인한다. Host Key가 변경된 경우 단순히 경고를 무시하지 않는다.

| 명령어 | 역할 |
|---|---|
| `ssh` | 원격 로그인 및 명령 실행 |
| `ssh-keygen` | 인증용 키 생성 및 지문 조회 |
| `ssh-agent`, `ssh-add` | 키 사용을 위한 Agent 관리 |
| `scp` | 파일 복사 |
| `sftp` | 대화형 파일 전송 |
| `rsync` | 변경분 중심의 동기화 |

이 절의 USER와 SERVER는 자신이 사용하도록 허가받은 원격 계정과 서버 이름으로 바꾸어 실행한다.

### ssh — 원격 Shell과 명령 실행 {#cmd-ssh}

```bash
ssh USER@SERVER
ssh USER@SERVER 'pwd; hostname'
```

첫 번째는 원격 Shell을 열고 두 번째는 원격 명령을 실행한 뒤 종료한다. 작은따옴표는 명령 문자열의 로컬 확장을 방지한다. `-p PORT`로 접속 포트를 지정한다. `ssh -v`는 진단에 도움이 되지만 로그를 공유하기 전에 민감한 정보를 제거한다.

**접속 설정 확인**

```bash
ssh -G -p 2222 researcher@example.invalid | grep -E '^(user|hostname|port) '
```

`-G`는 적용된 설정을 출력하고 원격 접속은 하지 않는다. 실제 접속에는 허가된 서버 주소와 계정이 필요하다. 서버 Host Key 검증은 상대 서버의 신원을 확인하는 절차이고 사용자 공개키 인증은 사용자 신원을 증명하는 별도의 절차이다. 알려지지 않은 서버의 지문은 관리자가 제공한 신뢰 가능한 값과 대조한다.

### ssh-keygen — SSH 키 생성 및 확인 {#cmd-ssh-keygen}

```bash
ssh-keygen -t ed25519 -f ./demo_key -C 'reference-demo'
ssh-keygen -lf ./demo_key.pub
```

새로운 실습 디렉터리에서 실행한다. 개인 키는 비밀이며 공개 키와 구별한다. 암호문을 설정할 수 있다. 두 번째 명령은 공개 키의 Fingerprint를 표시한다. 기존 키 경로를 덮어쓰지 않도록 주의한다. 실습 키를 실제 서버에 등록할 필요는 없다.

### ssh-agent — SSH 인증 Agent 관리 {#cmd-ssh-agent}

```bash
ssh-agent bash
```

새 Bash를 Agent 환경과 함께 실행한다. 이 Shell에서 `ssh-add`로 키를 등록하고 작업을 마친 후 `exit`한다. Agent Socket에 접근할 수 있는 주체의 키 사용 가능성을 고려해야 한다. Agent Forwarding은 신뢰하는 환경에서 필요한 경우에만 사용한다.

**활용 및 해석**

Agent는 개인키 파일을 서버로 전송하는 대신 로컬 인증 작업을 제공한다. `SSH_AUTH_SOCK`은 Agent와 통신하는 소켓의 경로이다. Agent 환경이 없는 Shell에서는 `ssh-add`가 연결에 실패할 수 있다. 공유 서버에서는 Agent 소켓과 Forwarding의 신뢰 범위를 특히 주의한다.

### ssh-add — Agent에 키 등록 및 조회 {#cmd-ssh-add}

```bash
ssh-add ./demo_key
ssh-add -l
```

실행 중인 Agent에 실습용 개인 키를 등록하고 등록된 키 지문을 조회한다. `-d`는 지정한 키를 Agent에서 제거한다. 키 파일 자체를 삭제하는 명령은 아니다.

**활용 및 해석**

`ssh-add -t 600 ./demo_key`는 실습 키를 600초 동안 등록한다. `ssh-add -l`은 지문 목록, `ssh-add -L`은 공개키 목록을 표시한다. 별도로 만든 실습 키만 사용하며 개인키 내용을 출력하거나 공유하지 않는다.

### scp — 원격 파일 복사 {#cmd-scp}

```bash
scp results.tsv USER@SERVER:~/results.tsv
```

로컬 파일을 원격 서버로 복사한다. 반대 방향으로 복사하려면 원격 경로를 먼저 지정한다. `-r`은 디렉터리 복사, `-P`는 포트 지정이다. 현대 OpenSSH의 scp는 기본적으로 SFTP 프로토콜을 사용한다. 기존 파일 덮어쓰기와 원격 경로를 확인한다.

### sftp — 대화형 파일 전송 {#cmd-sftp}

```bash
sftp USER@SERVER
```

접속 후 `ls`, `pwd`, `get results.tsv`, `put results.tsv`, `bye` 등의 SFTP 명령을 사용한다. 로컬 디렉터리는 `lpwd`, `lcd`로 확인 및 변경한다. `get`과 `put`의 방향을 혼동하지 않는다.

### rsync — 파일 및 디렉터리 동기화 {#cmd-rsync}

```bash
rsync -avn experiment/ backup/
rsync -av experiment/ backup/
```

첫 줄은 Dry Run이며 실제 변경을 하지 않는다. 두 번째는 복사를 실행한다. 원본 경로 끝의 `/`는 디렉터리 자체가 아니라 그 내용물을 대상으로 하는 의미를 가진다. `-a`는 Archive 모드, `-v`는 상세 표시, `-n`은 Dry Run이다. 원격 전송에는 `USER@SERVER:PATH`를 사용할 수 있다. `--delete`는 대상의 여분 파일을 삭제하므로 실제 실행 전에 Dry Run 결과를 확인해야 한다.

**전송 범위 비교** — `rsync -a src/ dst/`는 src의 내용을 dst에 복사하지만 `rsync -a src dst/`는 일반적으로 dst 아래 src 디렉터리를 만든다. `-i`는 변경 항목을 표시한다. `-c`는 기본 크기·수정 시간 비교 대신 checksum 비교를 사용하므로 파일 전체를 읽는 비용이 증가할 수 있다. 동기화는 버전별 백업이나 복구 가능성을 자동 보장하지 않는다.

## 참고자료

- <https://www.man7.org/linux/man-pages/man8/ip.8.html> — iproute2의 주소와 링크, 경로 객체에 대한 사용 형식.
- <https://curl.se/docs/manpage.html> — HTTP 요청, 오류 처리, TLS와 파일 전송 옵션.
- <https://www.openssh.com/manual.html> — SSH 접속, 인증, 원격 파일 전송의 공식 매뉴얼 모음.
- <https://download.samba.org/pub/rsync/rsync.1> — 동기화 방식과 경로 표기, Dry Run 및 삭제 옵션의 참고자료 후보.


## 연결 구성과 패킷 관찰

ip와 ss는 상태를 조회하고 nmcli는 NetworkManager를 이용해 연결을 관리한다. 패킷 분석은 승인된 실험 환경에서만 진행한다.

| 명령어 | 역할 |
|---|---|
| `nmcli` | NetworkManager 연결 상태 조회 |
| `nc` | TCP 및 UDP 연결 실험 |
| `tcpdump` | 패킷 헤더 및 트래픽 관찰 |
| `tshark` | 터미널 기반 패킷 분석 |

### nmcli — NetworkManager 연결 상태 조회 {#cmd-nmcli}

장치와 연결 프로파일을 조회하거나 관리한다. device status는 장치 상태를 표시한다.

**예제**

```bash
nmcli device status
```

NetworkManager 실행 환경에서 장치와 연결 상태를 표시한다. 서비스가 없는 컨테이너나 서버에서는 동작하지 않을 수 있다.

**장치와 연결 프로파일**

NetworkManager에서 장치는 실제 인터페이스이고 연결 프로파일은 IP 및 연결 설정의 집합이다. 활성 연결과 저장된 프로파일은 다를 수 있다.

```bash
nmcli device status
nmcli connection show --active
```

현재 장치와 활성 연결을 비교한다. 원격 연결 중 네트워크 설정을 변경하면 접속이 끊길 수 있으므로 조회와 변경을 구별한다.

### nc — TCP 및 UDP 연결 실험 {#cmd-nc}

Netcat 계열 도구이다. 연결 테스트와 간단한 데이터 전송에 사용하지만 구현마다 옵션이 다르다.

**예제**

```bash
nc -h
```

설치된 구현의 도움말을 확인한다. 실제 연결은 본인에게 권한이 있는 로컬 실험 서비스에 한정한다.

**활용 및 해석**

Ubuntu의 OpenBSD Netcat 구현을 기준으로 `-z`는 데이터를 보내지 않고 연결 가능성을 검사하고 `-w`는 시간 제한을 지정한다. 자신의 컴퓨터에서 이미 실행 중인 서비스만 검사하는 예이다.

```bash
nc -vz -w 2 127.0.0.1 8000
```

서버가 해당 포트에서 수신 중이어야 성공한다. 연결 성공은 HTTP 응답이나 응용 프로그램의 정상 동작까지 보장하지 않는다. HTTP는 `curl`, 수신 소켓은 `ss`로 확인한다. 다른 시스템은 허가를 받은 경우에만 검사한다.

### tcpdump — 패킷 헤더 및 트래픽 관찰 {#cmd-tcpdump}

네트워크 인터페이스에서 패킷을 캡처하거나 저장된 캡처를 분석한다. -r은 저장된 파일 읽기, -c는 패킷 수 제한이다.

**예제**

```bash
tcpdump --version
```

설치 상태를 확인한다. 실제 캡처는 권한이 필요하고 민감한 데이터가 포함될 수 있다.

**저장된 패킷의 제한된 분석**

실시간 캡처 대신 자신의 실습에서 생성한 PCAP을 분석하면 관리자 권한과 실제 네트워크 트래픽에 대한 의존성을 줄일 수 있다.

```bash
tcpdump -nn -r demo.pcap -c 5
```

처음 최대 다섯 패킷을 읽는다. -nn은 이름 및 서비스명 해석을 억제한다. demo.pcap이 준비되어 있어야 하며 타인의 트래픽을 무단으로 수집하지 않는다.

### tshark — 터미널 기반 패킷 분석 {#cmd-tshark}

Wireshark의 CLI 도구이다. 저장된 PCAP의 필드와 프로토콜을 상세하게 분석한다.

**예제**

```bash
tshark --version
```

설치된 버전을 확인한다. tcpdump와 필터 문법 및 상세 해석 기능이 다르다.

**저장된 캡처에서 필드 선택**

Wireshark의 Display Filter와 필드 선택을 사용하면 저장된 패킷을 구조화된 결과로 조사할 수 있다. 직접 만든 실습 PCAP만 사용한다.

```bash
tshark -r demo.pcap -Y "ip" -T fields -e ip.src -e ip.dst
```

IPv4 패킷의 출발지와 목적지 주소를 출력한다. -Y는 표시 필터이며 tcpdump의 캡처 필터와 문법이 다르다. PCAP에는 민감한 정보가 포함될 수 있다.

