# 기술 해설과 실무 예제

## 저장장치에서 파일까지

Linux에서 블록 장치, 파티션, 파일시스템, 연결 경로와 파일은 각각 다른 추상화 계층이다. 저장장치를 장착했다고 해서 파일을 바로 열 수 있는 것은 아니다. Kernel은 블록 장치를 인식하고, 파일시스템 드라이버는 저장된 구조를 해석하며, 연결된 파일시스템은 경로 이름을 통해 접근할 수 있다. 장치의 물리적 크기와 파일시스템에서 사용 가능한 공간, 파일이 실제 사용하는 블록의 양은 서로 다른 값이다.

![그림. 저장장치에서 파일까지의 계층과 조사 명령어](assets/storage-layers.png)

| 조사하려는 문제 | 적절한 명령어 | 결과를 해석할 때 주의할 점 |
|---|---|---|
| 어떤 장치가 연결되어 있는가 | `lsblk` | 장치와 파티션을 구별한다. |
| 파일시스템의 UUID는 무엇인가 | `blkid` | 조회 권한과 캐시 상태를 확인한다. |
| 어떤 경로에 연결되었는가 | `findmnt` | 연결 대상과 연결 위치는 다르다. |
| 파일시스템의 남은 공간은 얼마인가 | `df -h` | 예약 블록, 파일시스템 종류의 영향을 받는다. |
| 디렉터리의 파일 사용량은 얼마인가 | `du -sh` | Sparse File 및 Hard Link 처리에 주의한다. |

`df`에서 공간 부족이 나타나지만 `du`로 조사한 사용량은 작게 나올 수 있다. 대표적인 원인은 삭제된 파일이 여전히 프로세스에 의해 열린 상태인 경우이다. 디렉터리 항목이 제거되어도 열린 파일을 참조하는 프로세스가 존재하면 저장 공간의 해제가 지연된다. 권한이 허용된다면 `lsof +L1`로 링크 수가 0인 열린 파일을 조사할 수 있다. 운영 서비스의 파일을 임의로 삭제하거나 프로세스를 종료하기보다 먼저 서비스의 로그 관리 정책을 확인한다.

## 프로세스의 가상 메모리와 실제 사용량

프로세스의 가상 주소 공간은 실행 코드, 데이터, Heap, Stack 및 공유 라이브러리 등을 포함할 수 있다. 이 주소 공간의 크기가 곧바로 사용 중인 물리 메모리의 크기를 의미하지는 않는다. 아직 접근하지 않은 영역, 파일 기반 매핑, 공유 페이지 및 Swap 등으로 인해 측정 지표가 달라진다.

| 지표 | 의미 |
|---|---|
| VSZ/VIRT | 가상 주소 공간 크기 |
| RSS/RES | 현재 물리 메모리에 상주하는 페이지의 합계에 해당하는 지표 |
| PSS | 공유 페이지를 공유 프로세스 수에 비례하여 배분한 지표 |
| Available | 시스템에서 새 작업에 이용할 수 있을 것으로 추정하는 메모리 |

여러 프로세스의 RSS를 단순 합산하면 공유 페이지가 중복 계산될 수 있다. `free`는 시스템 전체, `ps`는 프로세스별 순간 상태, `pmap`은 매핑 구조, `vmstat`은 시간에 따른 시스템 활동을 관찰하는 데 적합하다. 컨테이너나 작업 스케줄러 환경에서는 호스트의 전체 메모리와 작업에 실제 허용된 메모리 제한도 구분한다.

```bash
free -h
ps -p $$ -o pid,vsz,rss,comm
vmstat 1 3
```

이 예제의 숫자는 시스템의 상태에 따라 달라진다. `vmstat`의 첫 행은 부팅 이후 평균에 해당하는 항목을 포함할 수 있으므로 후속 행과 동일한 시간 구간으로 해석하지 않는다. OOM 문제가 발생하면 메모리 사용량뿐 아니라 실행 환경에 적용된 제한과 Kernel 또는 Scheduler의 종료 기록을 함께 확인한다.

## 네트워크 장애를 계층별로 진단하는 방법

응용프로그램의 연결 실패는 이름 해석, IP 경로, TCP 연결, TLS 협상, HTTP 응답 등 여러 단계에서 발생할 수 있다. `ping`에 응답하지 않는다고 해서 HTTP 서비스도 사용할 수 없다는 뜻은 아니다. 반대로 IP 주소에 도달할 수 있어도 해당 포트의 서비스가 실행 중이지 않을 수 있다.

![그림. 네트워크 진단 단계와 대표 도구](assets/network-diagnosis.png)

| 단계 | 질문 | 명령어 |
|---|---|---|
| 이름 해석 | 이름을 주소로 해석할 수 있는가 | `getent ahosts`, `dig` |
| 인터페이스 및 경로 | 사용할 주소와 경로가 있는가 | `ip addr`, `ip route` |
| Socket | 로컬 서비스가 포트를 사용 중인가 | `ss -ltn` |
| 응용프로그램 | 요청과 응답의 상태는 무엇인가 | `curl` |
| 원격 실행 | SSH 인증과 접속이 가능한가 | `ssh` |

다음은 외부 네트워크와 관리자 권한이 필요 없는 진단 예제이다. 임시 디렉터리에서 Python HTTP 서버를 실행하고 다른 터미널에서 요청한다. 서버는 Loopback 주소에만 바인딩한다.

```bash
mkdir -p demo-http
printf 'OpenWith\n' > demo-http/index.html
python3 -m http.server 8765 --bind 127.0.0.1 --directory demo-http
```

다른 터미널에서 다음을 실행한다. 포트가 이미 사용 중이면 두 명령에서 동일한 다른 포트 번호를 선택한다.

```bash
ss -ltn
curl --fail --silent http://127.0.0.1:8765/
```

예상 출력은 `OpenWith`이다. 실습을 마친 후 서버를 실행한 터미널에서 Ctrl+C로 종료한다. HTTP 응답이 성공한다는 사실은 TLS, 원격 DNS 또는 외부 네트워크 접속이 검증되었다는 의미가 아니다.

## 실무 예제 — 연구 데이터의 무결성 Manifest

파일 복제와 데이터 무결성 확인은 별개의 단계이다. 먼저 입력 파일 목록을 확정하고 각 파일의 Hash를 계산한 후 복사본에서 동일한 Manifest를 검사한다. 다음 예제는 임시 작업 디렉터리에서 실행한다.

```bash
mkdir -p source backup
printf 'gene\tvalue\nTP53\t12.5\n' > 'source/sample A.tsv'
printf 'gene\tvalue\nEGFR\t25.7\n' > 'source/sample B.tsv'
(cd source && sha256sum -- *.tsv > SHA256SUMS)
cp -a source/. backup/
(cd backup && sha256sum -c SHA256SUMS)
```

두 파일의 검사 결과가 OK로 표시된다. 상대 경로를 기록했기 때문에 백업 위치에서도 동일한 Manifest를 사용할 수 있다. 원본 파일이 변경되거나 Manifest 자체가 신뢰할 수 없는 상태라면 검사 결과의 의미도 달라진다. Hash는 내용의 동일성 판단에 도움이 되지만 발신자 인증이나 원본 데이터의 과학적 정확성을 보장하지 않는다.

## 실무 예제 — TSV 데이터 검사 및 그룹별 집계

연구 데이터에서는 문자열 패턴의 확인, 수치 형식의 확인, 그룹별 계산을 구별한다. 다음 합성 데이터는 첫 행에 Header가 있으며 Tab으로 필드를 구분한다.

```bash
printf 'sample\tgroup\tvalue\nRNA01\tA\t10\nRNA02\tB\t20\nRNA03\tA\t14\n' > expression.tsv
awk -F '\t' 'NR==1 {next}
NF != 3 || $1 !~ /^RNA[0-9][0-9]$/ || $3 !~ /^[0-9]+([.][0-9]+)?$/ {bad=1; next}
{sum[$2]+=$3; count[$2]++}
END {if(bad) exit 2; for(g in sum) printf "%s\t%.2f\n",g,sum[g]/count[g]}' expression.tsv | LC_ALL=C sort
```

예상 출력은 A 그룹 12.00, B 그룹 20.00이다. 위 예제는 양수의 단순 소수 표기만 허용하며 과학적 표기법과 결측값은 별도 정책이 필요하다. 실제 분석에서 실패를 감지하려면 Bash에서 `set -o pipefail`을 적용하거나 각 단계의 종료 상태를 검사해야 한다. 그룹별 평균만으로 통계적 유의성을 주장할 수는 없다.

## 실무 예제 — 실행 환경을 기록하는 Run Manifest

연구 결과를 재현하려면 실행 명령, 입력 파일 식별 정보, 프로그램 버전 및 환경을 기록해야 한다. 전체 환경 변수를 무분별하게 저장하면 인증 정보가 포함될 수 있으므로 필요한 값만 기록한다.

```bash
{
    date -u '+%Y-%m-%dT%H:%M:%SZ'
    uname -srm
    bash --version | head -n 1
    python3 --version
    printf 'locale=%s\n' "${LANG-}"
    sha256sum expression.tsv
} > run-manifest.txt
```

Manifest는 재현성의 출발점이다. 사용한 소프트웨어의 의존성, 분석 매개변수, 난수 시드 및 Workflow 버전은 별도로 함께 기록한다. 실행 중 오류가 발생한 경우에는 출력 파일이 생성되었다는 사실만으로 성공을 판정하지 않고 종료 상태와 결과 구조를 검사한다.

## 참고자료와 연결되는 학습 경로

- [GNU Coreutils](https://www.gnu.org/software/coreutils/manual/): 파일, 시간, 권한, Hash 및 데이터 처리 명령어의 구현별 의미와 옵션을 확인하는 출발점이다.
- [Bash Reference Manual](https://www.gnu.org/software/bash/manual/): Expansion, Quoting, Redirection, Job Control 및 내장 명령의 동작 규칙을 확인한다.
- [Linux man-pages](https://man7.org/linux/man-pages/): 명령어 뒤에서 사용되는 시스템 호출과 프로세스·파일·Socket의 인터페이스를 조사한다.
- [SAMtools manual](https://www.htslib.org/doc/samtools.html), [SeqKit usage](https://bioinf.shenwei.me/seqkit/usage/): 서열 및 정렬 데이터 처리 명령을 형식에 맞게 선택한다.
- [Snakemake CLI](https://snakemake.readthedocs.io/en/stable/executing/cli.html), [Nextflow training](https://training.nextflow.io/latest/nextflow_run/): Workflow 실행 계획과 실제 실행, 결과 재사용의 차이를 이해하는 데 활용한다.
