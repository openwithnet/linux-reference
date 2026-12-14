# Part VII. 소프트웨어 및 시스템 관리

## 패키지 관리의 구조

배포판의 패키지 관리자는 프로그램 파일, 버전, 의존성 및 설치 상태를 관리한다. Python의 pip와 같은 언어별 패키지 관리자는 OS 패키지 관리자와 목적 및 관리 범위가 다르다. Ubuntu는 APT 및 dpkg를 사용한다. Fedora/RHEL 계열은 DNF 및 RPM을 사용한다. 조회 명령과 시스템을 변경하는 명령을 구분한다.

| 관리 계층 | Debian/Ubuntu | Fedora/RHEL 계열 |
|---|---|---|
| 저장소 및 의존성 처리 | `apt` | `dnf` |
| 로컬 패키지 및 설치 DB | `dpkg` | `rpm` |

### apt — Ubuntu 패키지 관리 {#cmd-apt}

```bash
apt list --installed
apt show bash
apt -s install bash
```

설치 상태와 패키지 정보를 조회하고 설치를 모의 실행한다. `apt update`는 패키지 목록을 갱신하며 설치된 패키지를 업그레이드하지 않는다. `apt upgrade`는 업그레이드를 수행한다. 실제 설치·업그레이드는 권한 및 의존성 변경을 수반한다. 스크립트에서는 안정적인 CLI를 위해 `apt-get` 사용을 고려한다.

### dpkg — Debian 패키지 데이터베이스 조회 {#cmd-dpkg}

```bash
dpkg -s bash
dpkg -L bash
```

설치된 패키지의 상태 및 파일 목록을 확인한다. `dpkg -S PATH`는 설치 DB에서 파일의 소속 패키지를 찾는다. `dpkg -i PACKAGE.deb`는 로컬 패키지 설치에 사용되지만 저장소에서 의존성을 자동으로 가져오는 APT와는 구별된다.

**파일의 소속 패키지 확인**

```bash
dpkg -S /usr/bin/bash
dpkg-query -W -f='${Package} ${Version}\n' bash
```

첫 명령은 등록된 파일 경로의 소속 패키지를 조회한다. 경로 통합(usrmerge)이나 심볼릭 링크 때문에 등록 경로와 현재 경로가 다를 수 있다. 두 번째는 설치 데이터베이스에서 패키지 버전을 조회한다. `apt`의 저장소 후보 버전과 구별한다.

### dnf — RPM 계열 저장소 및 패키지 관리 {#cmd-dnf}

```bash
dnf list --installed
dnf info bash
```

Fedora/RHEL 계열에서 설치된 패키지와 저장소 정보를 조사한다. Ubuntu 기본 도구가 아니다. 설치나 제거 전에 변경되는 패키지 목록을 확인한다. 구현 버전에 따라 세부 옵션이 다를 수 있다.

**활용 및 해석**

`dnf info bash`는 패키지 정보 조회에 사용하며 설정에 따라 저장소 메타데이터를 갱신할 수 있다. `rpm`은 개별 패키지 및 로컬 DB, `dnf`는 저장소와 의존성 해결 중심의 도구이다. Ubuntu에서는 보통 `apt`를 사용하며 배포판별 패키지 명령을 혼용하지 않는다.

### rpm — RPM 패키지 정보 조회 {#cmd-rpm}

```bash
rpm -q bash
rpm -ql bash
```

설치 여부와 버전, 설치 파일 목록을 조회한다. `rpm -qf PATH`는 파일의 소속 패키지를 찾는다. 저장소 의존성 해결과 패키지 DB 조회를 구별한다.

**활용 및 해석**

`rpm -qf /bin/bash`는 해당 경로의 소유 패키지를 조회하는 예이다. 실제 경로가 RPM DB에 등록되어 있어야 한다. `rpm -qp FILE.rpm`은 설치하지 않고 패키지 파일의 정보를 조회한다. Ubuntu의 dpkg DB와는 별개이다.

## 서비스, 로그 및 Kernel 메시지

| 도구 | 주된 대상 |
|---|---|
| `systemctl` | systemd Unit 상태 및 관리 |
| `journalctl` | systemd Journal 로그 |
| `dmesg` | Kernel 메시지 |
| `logger` | 시스템 로그로 메시지 전송 |

### systemctl — systemd 서비스 관리 {#cmd-systemctl}

```bash
systemctl list-units --type=service --state=running
systemctl status ssh.service
```

첫 번째는 현재 실행 중인 서비스 Unit을 조회한다. 두 번째는 Ubuntu의 OpenSSH 서비스가 설치된 경우 상태를 확인한다. `start`와 `enable`은 다르다. start는 현재 시작을, enable은 일반적으로 부팅 시 자동 시작을 위한 설정을 뜻한다. WSL 및 컨테이너에서는 systemd가 PID 1로 실행되지 않을 수 있다.

**상태 조사와 설정 조사**

```bash
systemctl is-active ssh.service
systemctl is-enabled ssh.service
systemctl cat ssh.service
```

각각 현재 활성 상태, 부팅 시 활성화 설정, Unit 정의를 조회한다. `is-active` 및 `is-enabled`의 비정상 종료 상태가 반드시 명령 실행 자체의 오류를 의미하지는 않는다. `daemon-reload`는 Unit 정의를 다시 읽는 기능이며 실행 서비스의 설정을 자동으로 다시 읽는 것은 아니다. systemd가 동작하는 허가된 환경에서 검증한다.

### journalctl — 서비스 및 시스템 로그 조회 {#cmd-journalctl}

```bash
journalctl -b -n 20
journalctl -u ssh.service --since today
```

현재 부팅의 최근 메시지 20개와 오늘의 SSH 서비스 로그를 조회한다. `-f`는 추가되는 로그를 관찰한다. 로그 접근 권한과 보존 정책에 따라 결과가 제한될 수 있다.

**장애 조사 예제**

```bash
journalctl -u ssh.service -b -p warning --no-pager
```

현재 부팅에서 SSH 서비스의 warning 이상 심각도 로그를 출력한다. `--no-pager`는 스크립트에서 Pager 사용을 피하는 데 유용하다. 오류 시각과 관련 Unit을 먼저 좁히고 필요한 경우 주변 로그도 조사한다. 로그에는 사용자 이름, 주소 등 민감한 정보가 포함될 수 있다.

### dmesg — Kernel 메시지 조회 {#cmd-dmesg}

```bash
dmesg --level=err,warn
```

Kernel이 기록한 오류 및 경고 수준 메시지를 조사한다. 장치 초기화, I/O 오류, 메모리 문제의 단서를 얻을 수 있다. 일반 사용자의 읽기 권한이 제한될 수 있으며 이는 시스템 오류와 구별한다.

**Kernel 로그의 해석**

Kernel Ring Buffer는 장치 인식 및 드라이버 문제의 단서를 제공한다. 일반 응용 프로그램 로그와는 다르다.

```bash
dmesg --level=err,warn | tail -n 20
```

최근 오류와 경고 중 일부를 확인한다. 배포판의 보안 정책에 따라 일반 사용자의 조회가 제한될 수 있다. systemd 환경에서는 journalctl -k도 관련된다.

### logger — 시스템 로그에 메시지 기록 {#cmd-logger}

```bash
logger -t openwith-demo 'analysis finished'
```

지정한 태그와 메시지를 로컬 로그 시스템에 전달한다. 수집 방식 및 저장 위치는 시스템 설정에 의존한다. 로그에 인증 정보나 민감한 연구 데이터를 남기지 않는다.

**로그에 식별 가능한 메시지 남기기**

프로그램의 상태를 시스템 로그에 전달할 때 Tag를 지정하면 다른 메시지와 구별하기 쉽다. 자신의 실습 메시지만 기록한다.

```bash
logger -t openwith-demo "sample processing completed"
journalctl -t openwith-demo -n 5 --no-pager
```

systemd journal이 구성되고 읽기 권한이 있는 경우 기록을 확인한다. 비밀 토큰이나 환자 식별정보 등은 로그에 남기지 않는다.

## 작업 예약

반복 작업은 cron, 한 번만 예약하는 작업은 at, 현재 프로세스의 백그라운드 실행은 Shell Job Control에 해당한다. 이들은 동일한 기능이 아니다. systemd timer도 예약 작업을 구성하는 다른 방식이다.

### crontab — 사용자별 반복 작업 관리 {#cmd-crontab}

```bash
crontab -l
```

현재 사용자의 등록된 작업을 확인한다. `crontab -e`로 편집한다. 일반적인 사용자 crontab은 분, 시, 일, 월, 요일, 명령으로 구성된다. 예를 들어 `0 3 * * * /home/user/backup.sh`는 매일 03시에 스크립트를 실행하도록 지정한다. 실제 등록 전에 절대 경로와 권한, 시간대 및 환경 변수를 확인한다. 사용자 crontab과 시스템 crontab의 형식 차이에도 주의한다.

**예약 환경의 주의점** — Cron의 PATH와 작업 디렉터리는 대화형 Shell과 다를 수 있다. 절대 경로와 명시적인 로그 경로를 사용하는 것이 좋다. 예를 들어 `15 2 * * * /home/researcher/bin/report.sh >> /home/researcher/report.log 2>&1`은 매일 02:15 실행을 뜻한다. 실제 파일과 권한 및 서버 시간대를 확인한다. 이 예시는 예약을 설치하지 않는다.

### cron — 예약 작업 실행 데몬 {#cmd-cron}

```bash
systemctl status cron.service
```

Ubuntu에서 cron 서비스가 설치되어 실행 중인지 확인한다. cron은 일반적으로 데몬이며 사용자가 직접 시작하는 명령으로 사용하는 것이 아니다. Fedora 계열에서는 crond라는 서비스 이름을 사용할 수 있다. 스케줄 등록과 데몬 실행은 별도의 문제이다.

**예약 서비스와 개별 예약의 관계**

cron은 예약된 명령을 실행하는 서비스이고 crontab은 예약 목록을 관리하는 도구이다. 서비스 조회와 예약 변경을 구별한다.

```bash
systemctl status cron --no-pager
crontab -l
```

Ubuntu의 일반적인 서비스 이름을 가정한다. 다른 배포판은 crond 등 다른 이름을 사용할 수 있으며 개인 예약 목록이 없을 수도 있다.

### at — 일회성 작업 예약 {#cmd-at}

```bash
atq
```

대기 중인 일회성 작업을 조회한다. `at 17:00`을 실행하면 대화형으로 실행할 명령을 입력할 수 있고 Ctrl-D로 등록을 마친다. `atd` 서비스와 권한이 필요하다. 실제 예약은 실습 환경에서만 수행한다.

**한 번만 실행할 작업**

cron이 반복 예약에 적합하다면 at은 특정 시각에 한 번 실행할 작업에 적합하다. atd가 실행되어야 한다.

```bash
atq
```

현재 사용자의 대기 작업을 조회한다. 실제 예약은 시스템에 상태를 남기므로 실습 환경에서만 등록하고 필요 없으면 atrm으로 취소한다.

## 참고자료

- <https://manpages.ubuntu.com/> — Ubuntu 버전별 APT, dpkg, cron 매뉴얼을 확인하는 출발점.
- <https://www.freedesktop.org/software/systemd/man/> — Unit, 서비스 상태, Journal 및 타이머의 상세 설명.
- <https://docs.kernel.org/admin-guide/> — Kernel의 관리 인터페이스 및 진단 기능을 이해하는 데 활용한다.


## 패키지 조회와 서비스 호환 도구

패키지 설치 전 출처와 버전을 확인한다. 서비스 조작은 실행 중인 프로그램에 영향을 미친다.

| 명령어 | 역할 |
|---|---|
| `apt-cache` | APT 패키지 정보 조회 |
| `snap` | Snap 패키지 관리 |
| `flatpak` | Flatpak 응용프로그램 관리 |
| `service` | 서비스 관리 호환 인터페이스 |

### apt-cache — APT 패키지 정보 조회 {#cmd-apt-cache}

설치 없이 패키지 메타데이터를 조사한다. policy는 후보 버전과 저장소 정보를 보여주며 show는 설명을 표시한다.

**예제**

```bash
apt-cache policy bash
```

설치 버전과 후보 버전이 표시될 수 있다. 로컬 패키지 색인의 최신성에 의존한다.

**설치 전 조사**

```bash
apt-cache policy bash
apt-cache depends bash
```

`policy`는 설치 버전과 후보 버전, 저장소 우선순위를 확인할 때 사용한다. `depends`는 의존 관계를 조회한다. 로컬 패키지 색인의 최신성에 따라 결과가 달라진다. 실제 설치 계획은 `apt -s install`로 별도 확인한다.

### snap — Snap 패키지 관리 {#cmd-snap}

Snap 패키지의 설치와 갱신 및 조회에 이용한다.

**예제**

```bash
snap list
```

설치된 Snap 목록을 표시한다. snapd가 동작해야 하며 일반 apt 패키지 목록과는 다르다.

**활용 및 해석**

`snap info NAME`은 특정 패키지 정보와 채널을 조회한다. `snap list`는 설치된 Snap을 보여준다. Snap의 격리 및 자동 갱신 정책은 일반 deb 패키지 관리와 다르다. 연구 환경에서는 사용한 패키지의 실제 revision과 버전을 기록한다.

### flatpak — Flatpak 응용프로그램 관리 {#cmd-flatpak}

주로 데스크톱 응용프로그램의 설치 환경을 관리한다.

**예제**

```bash
flatpak list
```

설치된 응용프로그램 및 Runtime 목록이 표시된다. 시스템 설치와 사용자 설치 범위를 구분한다.

**활용 및 해석**

`flatpak list --app`은 설치된 응용프로그램, `flatpak remotes`는 설정된 저장소를 조회한다. 사용자별 설치와 시스템 전체 설치를 구분한다. Sandbox 권한에 따라 응용프로그램의 파일 접근 범위가 달라질 수 있다.

### service — 서비스 관리 호환 인터페이스 {#cmd-service}

서비스 상태 조회 및 제어를 제공하는 호환 명령이다. systemd 환경에서는 systemctl이 더 직접적인 정보를 제공한다.

**예제**

```bash
service --status-all
```

지원 환경에서 서비스 상태 목록을 조회한다. 서비스를 시작하거나 중지하는 예제는 운영 시스템에서 수행하지 않는다.


## 암호화 및 데이터 인증

Hash, 전자 서명, 암호화는 다른 기능이다. 비밀번호나 개인 키는 명령 이력과 로그에 남기지 않는다.

| 명령어 | 역할 |
|---|---|
| `gpg` | 파일 서명 및 암호화 도구 |
| `openssl` | 암호 및 TLS 관련 도구 |

### gpg — 파일 서명 및 암호화 도구 {#cmd-gpg}

OpenPGP 형식의 공개키 관리, 서명 검증 및 암호화를 제공한다.

**예제**

```bash
gpg --version
```

지원 알고리즘과 버전을 표시한다. 신뢰할 수 있는 경로에서 공개키의 Fingerprint를 검증해야 한다.

**활용 및 해석**

서명 검증은 파일 암호화와 다르다. 공개키와 서명 파일을 확보한 뒤 서명을 검증할 수 있다.

```bash
gpg --verify dataset.tar.sig dataset.tar
```

예제 파일은 실제 배포자가 제공한 파일로 대체한다. 유효한 서명만으로 서명자의 신원이 신뢰할 만하다는 결론을 내리지 않는다. 신뢰할 수 있는 경로에서 공개키 지문을 확인해야 한다. 개인키는 외부에 공유하지 않는다.

### openssl — 암호 및 TLS 관련 도구 {#cmd-openssl}

TLS 및 암호화 라이브러리의 명령행 도구이다. dgst는 해시 및 서명 관련 작업을 제공한다.

**예제**

```bash
printf ABC | openssl dgst -sha256
```

ABC의 SHA-256 해시를 표시한다. 해시 계산은 암호화나 발신자 인증과 동일하지 않다.

**파일의 해시와 인증서 조회**

```bash
printf 'sample\n' > sample.txt
openssl dgst -sha256 sample.txt
sha256sum sample.txt
```

두 도구의 SHA-256 값은 동일하지만 출력 형식은 다르다. 인증서 파일이 있다면 `openssl x509 -in cert.pem -noout -subject -issuer -dates`로 주요 정보를 조회할 수 있다. 정보 조회만으로 인증서 체인의 신뢰성을 검증한 것은 아니다. 개인키를 로그에 출력하지 않는다.

