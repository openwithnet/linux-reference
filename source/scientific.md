# Part IX. 과학 계산과 HPC의 실행 환경

## 로컬 실행과 Cluster 실행

과학 계산은 데이터 준비, 실행 환경 선택, 작업 제출, 실행 상태 관찰, 결과 및 로그 검증의 과정으로 이루어진다. HPC Cluster에서는 자원을 공유하기 때문에 계산 노드의 사용을 Scheduler가 관리한다. 로컬에서 백그라운드 작업을 실행하는 것과 Cluster에 작업을 제출하는 것은 서로 다르다. Docker, Podman 및 Apptainer CLI는 이 Reference의 범위에서 제외한다.

| 단계 | 대표 도구 |
|---|---|
| 데이터 준비 및 검사 | `find`, `sha256sum`, `h5dump`, `h5ls` |
| 실행 환경 | `module`, `conda`, `venv` |
| 작업 제출 및 실행 | `sbatch`, `srun`, `salloc` |
| 상태 및 이력 | `squeue`, `sinfo`, `sacct` |
| GPU 관찰 | `nvidia-smi` |

## 과학 데이터 파일 검사

### h5dump — HDF5 파일의 구조 및 내용 조사 {#cmd-h5dump}

```bash
h5dump -H experiment.h5
```

Header 정보만 조회하여 Dataset과 Group의 구조 및 자료형을 파악한다. 전체 내용을 출력하면 대규모 Dataset에서 출력량이 매우 커질 수 있다. `-d /PATH`는 특정 Dataset을 지정할 때 사용한다.



**구조 검사와 값 검사**

h5py가 설치된 Python 환경에서 작은 HDF5 파일을 만든다.

```bash
python3 -c 'import h5py; f=h5py.File("demo.h5","w"); f["signal"]=[1,2,3]; f.close()'
h5dump -H demo.h5
h5dump -d /signal demo.h5
```

첫 명령의 Header에는 Dataset 이름, 자료형 및 크기가 나타나고 두 번째 조회에서는 값 1, 2, 3을 확인한다. 큰 Dataset에서는 `-H`로 구조부터 조사한다. 도구 및 h5py 설치 환경에서 별도 검증한다.

### h5ls — HDF5 객체 목록 조회 {#cmd-h5ls}

```bash
h5ls -r experiment.h5
```

HDF5 내부 객체를 재귀적으로 나열한다. 파일시스템의 ls와 유사한 목적이지만 HDF5 내부의 논리적 계층 구조를 관찰한다. 수치 데이터 전체를 검사하는 도구와 구별한다.



**파일 내부의 경로 조회**

```bash
h5ls -r demo.h5
h5ls -v demo.h5/signal
```

h5dump 실습에서 만든 파일을 사용한다. `/signal` 객체와 크기를 찾아낸 후 상세 속성을 조회한다. HDF5 내부 경로는 OS 파일 경로와 구별한다. 객체 목록의 정상 출력이 전체 수치의 정확성을 증명하지는 않는다.

### ncdump — NetCDF 데이터의 구조 조사 {#cmd-ncdump}

```bash
ncdump -h simulation.nc
```

Dimension, Variable, Attribute를 포함한 Header를 출력한다. 기후·물리 시뮬레이션 등의 다차원 데이터 구조를 확인하는 데 활용한다. 파일이 NetCDF 형식이어야 한다.



**헤더와 특정 변수 조회**

```bash
ncdump -h simulation.nc
ncdump -v temperature simulation.nc
```

두 번째 예제는 temperature라는 변수가 있는 파일을 가정한다. 차원, 변수와 단위 Attribute를 먼저 조사한 다음 관심 변수를 확인한다. 대규모 변수의 전체 출력은 피하고 부분 데이터 접근이 필요하면 NetCDF API 등을 활용한다.

## HPC 자원 요청 및 상태 확인

아래 예제는 Slurm이 설치되고 사용 권한이 있는 Cluster에서 수행한다. 시간 제한, Memory 및 Partition 정책은 기관마다 다르다. 작업 제출이나 취소는 실제 Cluster에서 자원을 사용하는 행위이므로 실습 계정과 정책을 확인한다.

### sbatch — Batch 작업 제출 {#cmd-sbatch}

```bash
#!/bin/bash
#SBATCH --job-name=demo
#SBATCH --time=00:01:00
#SBATCH --cpus-per-task=1
#SBATCH --mem=256M
#SBATCH --output=demo-%j.log
set -e
hostname
```

위 내용을 demo.sh로 저장한다.

```bash
sbatch demo.sh
```

스크립트를 Scheduler에 제출한다. 출력된 Job ID는 제출이 접수되었다는 의미이며 계산이 완료되었다는 뜻은 아니다. `%j`는 Job ID를 로그 파일명에 반영한다. 실제 실행 가능 여부는 Cluster 정책과 자원 상태에 의존한다.

### srun — Slurm 작업 또는 Job Step 실행 {#cmd-srun}

```bash
srun --ntasks=1 --time=00:01:00 hostname
```

Slurm을 통해 명령을 실행한다. 기존 할당 안에서 Job Step을 실행할 수도 있으며 할당이 없다면 새로운 자원 할당을 요청할 수 있다. MPI 작업에서는 Task 수와 CPU 수의 의미를 구분한다.

**Task 수와 CPU 수**

Slurm에서 Task 수는 실행 단위의 수이고 CPU 수는 각 Task에 할당되는 CPU 자원의 수이다. MPI와 다중 스레드 작업에서 두 값을 구별한다.

```bash
srun --ntasks=1 --cpus-per-task=2 --time=00:01:00 hostname
```

한 Task를 실행하도록 요청한다. 실제 배치와 승인 여부는 클러스터 설정에 의존한다. 일반 Linux PC에서는 Slurm 환경 없이 실행할 수 없다.

### salloc — 대화형 자원 할당 {#cmd-salloc}

```bash
salloc --time=00:05:00 --ntasks=1
```

대화형 작업을 위한 자원을 요청한다. 할당된 자원 위에서 `srun`을 이용하여 작업을 실행할 수 있다. 작업을 마친 후 할당을 종료해야 한다.

**할당과 실행의 차이**

salloc은 자원을 확보하는 작업이며 계산 프로그램의 실행 자체와 구별된다. 할당된 자원에서 srun으로 프로그램을 실행할 수 있다.

```bash
salloc --ntasks=1 --cpus-per-task=1 --time=00:02:00
# 할당이 완료된 Shell에서 실행
srun hostname
exit
```

클러스터 정책에 따라 대기하거나 실패할 수 있다. 실습이 끝나면 할당을 종료하여 자원을 반환한다.

### squeue — 대기 및 실행 중인 작업 조회 {#cmd-squeue}

```bash
squeue -u "$USER"
```

자신의 작업 상태를 조회한다. PD는 Pending, R은 Running을 의미한다. 대기 상태의 이유를 확인하고 단순히 오래 기다린다는 이유만으로 작업 실패라고 판단하지 않는다.



**대기 이유와 시간 확인**

```bash
squeue -u "$USER" -o '%.18i %.9P %.8T %.10M %.30R'
```

Job ID, Partition, 상태, 실행 시간, 대기 이유 또는 노드 정보를 조회한다. 대기 이유가 Resources이면 자원 할당을 기다리는 상태일 수 있으며 Priority는 우선순위와 관련된다. 상태 및 사유는 순간 관찰 결과이고 Cluster 정책에 따라 달라진다.

### sinfo — Cluster 자원 및 Partition 상태 조회 {#cmd-sinfo}

```bash
sinfo -s
```

Partition 및 노드 상태를 요약한다. 실제 제출 권한, 자원 제한 및 Queue 정책은 기관의 설명을 참조한다.

**동작 원리와 활용**

Partition 및 노드의 상태를 조회한다. idle, alloc, down 등은 자원 상태를 나타내며 현재 사용자가 해당 자원을 요청할 수 있다는 보장은 아니다.

```bash
sinfo -o "%P %a %D %t"
```

Partition, 가용 상태, 노드 수와 상태를 표시한다. 실제 Cluster에서 검증한다.

### sacct — 실행 이력 및 자원 사용 기록 {#cmd-sacct}

```bash
sacct -j JOB_ID --format=JobID,State,Elapsed,ExitCode,MaxRSS
```

JOB_ID를 실제 작업 번호로 바꾸어 실행한다. 실행 시간, 종료 상태, 기록된 메모리 사용량 등을 조사한다. 회계 기능의 구성과 Job Step에 따라 MaxRSS 등의 값이 비어 있을 수 있다. 정상 종료와 계산 결과의 타당성을 구분한다.



**종료 상태와 자원 사용량 비교**

```bash
sacct -j JOB_ID --format=JobID,State,ExitCode,Elapsed,ReqMem,MaxRSS
```

실제 Job ID로 대체한다. ExitCode는 종료 코드와 Signal 정보를 포함하며 MaxRSS는 기록된 최대 Resident Set Size를 나타낸다. Job과 Step의 행을 구분하고 MaxRSS가 비어 있거나 집계 방식이 다를 수 있음을 고려한다. 요청 메모리와 실제 관찰값을 비교하여 다음 실행의 요청량을 조정할 수 있으나 과학 결과 검증은 별도로 수행한다.

### scancel — 작업 취소 {#cmd-scancel}

```bash
squeue -u "$USER"
# 자신의 작업 번호를 확인한 뒤 필요한 경우에만 실행
scancel JOB_ID
```

자신의 작업을 취소한다. 잘못된 작업 번호를 사용하지 않도록 사전에 확인한다. 취소 시 일부 결과 파일만 남을 수 있으며 이를 정상 완료 결과로 처리하지 않는다.

**동작 원리와 활용**

Slurm에 제출한 작업의 취소를 요청한다. 실행 중인 작업의 결과가 일부만 남을 수 있으므로 완료 여부를 별도로 검증한다.

```bash
squeue -u "$USER"
# 자신의 작업 ID 확인 후에만: scancel JOB_ID
```

조회만 수행하며 실제 취소는 허가된 Cluster에서 확인한다.

## 실행 환경과 GPU 관찰

### module — HPC 소프트웨어 환경 선택 {#cmd-module}

```bash
module avail
module list
```

Environment Modules 또는 Lmod가 구성된 환경에서 사용할 수 있는 소프트웨어와 현재 선택 상태를 조사한다. module은 Shell 함수로 제공되는 경우가 많다. `module load NAME`에서 실제 모듈 이름과 버전은 기관의 목록을 확인한다.

**환경 모듈과 실행 파일 선택**

HPC 모듈은 PATH나 라이브러리 검색 환경을 조정할 수 있다. 패키지를 개인 환경에 설치하는 것과는 다르다.

```bash
module list
module avail
command -v python3
```

현재 활성화된 모듈과 실제 선택되는 실행 파일을 비교한다. module은 Shell 초기화가 되어 있는 클러스터 환경에서만 제공될 수 있다.

### conda — 과학 계산용 패키지 환경 관리 {#cmd-conda}

```bash
conda env list
conda list
```

설치된 환경과 현재 환경의 패키지 정보를 확인한다. Python 가상환경과 달리 Python 이외의 라이브러리 및 프로그램 의존성도 관리할 수 있다. 채널, 플랫폼, 버전 및 라이선스 정책을 확인한다.

**환경의 명시적 기록**

환경 이름만으로 설치된 패키지와 빌드 버전을 복원하기는 어렵다. 현재 환경의 기록을 남긴다.

```bash
conda list --explicit > environment-explicit.txt
conda env export --from-history > environment-history.yml
```

첫 파일은 플랫폼별 구체적인 패키지 기록에 유용하고 두 번째는 직접 요청한 패키지를 중심으로 환경을 기술한다. 공개하기 전에 저장소 URL과 민감한 경로를 점검한다.

### nvidia-smi — NVIDIA GPU 상태 관찰 {#cmd-nvidia-smi}

```bash
nvidia-smi
nvidia-smi --query-gpu=index,name,memory.used,memory.total,utilization.gpu --format=csv
```

GPU 이름, 메모리 사용량, GPU 사용률을 관찰한다. GPU 메모리 사용량과 연산 사용률은 서로 다른 지표이다. NVIDIA Driver가 구성된 환경에서 실행해야 하며 AMD GPU에는 다른 도구가 필요하다.



**GPU 메모리와 사용률 구분**

```bash
nvidia-smi --query-gpu=index,memory.used,memory.total,utilization.gpu --format=csv -l 2
```

2초 간격으로 관찰하며 Ctrl+C로 종료한다. 메모리 점유량이 높더라도 GPU 연산 사용률이 낮을 수 있다. 데이터 공급 지연, CPU 전처리, 동기화 등 여러 원인이 있으므로 이 수치만으로 병목을 확정하지 않는다. GPU와 드라이버가 있는 환경에서 검증해야 한다.

## 참고자료

- <https://slurm.schedmd.com/quickstart.html> — Slurm의 자원 할당, 작업 제출 및 실행 흐름.
- <https://slurm.schedmd.com/sbatch.html> — Batch Script와 자원 요청 옵션.
- <https://slurm.schedmd.com/sacct.html> — 작업 이력 및 자원 사용 기록의 항목별 의미.
- <https://docs.hdfgroup.org/> — HDF5 파일 형식과 도구의 참고자료 후보.


## 과학 파일과 Workflow의 확장 도구

일반 텍스트 도구와 달리 생명과학 파일의 구조를 이해하는 도구를 이용한다. 도구가 성공적으로 실행되어도 과학적 해석의 타당성은 별도로 검증한다.

| 명령어 | 역할 |
|---|---|
| `samtools` | 정렬된 Sequencing 데이터 조사 |
| `seqkit` | FASTA 및 FASTQ 서열 처리 |
| `bedtools` | 유전체 구간 연산 |
| `mamba` | Conda 계열 환경 및 패키지 관리 |
| `parallel` | 여러 독립 작업의 병렬 실행 |
| `snakemake` | 파일 의존성 기반 Workflow 실행 |
| `nextflow` | 데이터 흐름 기반 Workflow 실행 |

### samtools — 정렬된 Sequencing 데이터 조사 {#cmd-samtools}

SAM/BAM/CRAM 형식의 처리 도구이다. view는 레코드, flagstat은 FLAG별 통계, quickcheck는 빠른 구조 검사를 제공한다.

**예제**

```bash
samtools flagstat sample.bam
```

실제 BAM 파일이 필요한 예제이다. 출력은 FLAG에 따른 매핑 및 기타 분류별 개수를 포함하며 quickcheck만으로 내부 전체 무결성이 증명되지는 않는다.



**합성 SAM 데이터로 실습**

```bash
printf '@HD\tVN:1.6\tSO:unsorted\n@SQ\tSN:chr1\tLN:100\nr1\t0\tchr1\t1\t60\t4M\t*\t0\t0\tACGT\tIIII\n' > demo.sam
samtools view -b -o demo.bam demo.sam
samtools sort -o demo.sorted.bam demo.bam
samtools index demo.sorted.bam
samtools view demo.sorted.bam chr1:1-4
```

마지막 명령은 r1 레코드를 출력하는 예이다. SAM은 텍스트, BAM은 압축 바이너리이며 좌표 기반 지역 조회에는 적절하게 정렬된 BAM과 색인이 필요하다. `flagstat`은 FLAG별 통계를 제공하며 정렬 순서 자체를 검증하는 도구는 아니다. SAM 지역 표현의 좌표는 BED와 다르다. 전용 도구 설치 환경에서 검증할 예제이다.

### seqkit — FASTA 및 FASTQ 서열 처리 {#cmd-seqkit}

서열 수와 길이 등을 조사하고 서열 형식에 맞는 검색 및 변환을 수행한다.

**예제**

```bash
printf '>s1\nACGT\n>s2\nAC\n' > demo.fa; seqkit stats demo.fa
```

두 서열, 총 길이 6인 합성 데이터의 통계를 확인한다.



**서열 선택과 통계 비교**

```bash
seqkit grep -p s1 demo.fa
seqkit fx2tab -n -l demo.fa
```

첫 명령은 s1 서열을 FASTA 형식으로 출력한다. 두 번째는 이름과 길이를 표 형태로 조회하는 예이다. 일반 grep은 FASTA Header와 여러 줄 서열의 관계를 이해하지 못하므로 레코드 단위 선택에는 전용 도구가 적합하다. 설치 환경에서 출력 형식을 확인한다.

### bedtools — 유전체 구간 연산 {#cmd-bedtools}

BED 등의 좌표 구간을 비교한다. intersect는 겹치는 구간을 찾는다.

**예제**

```bash
printf 'chr1\t10\t20\n' > a.bed; printf 'chr1\t15\t25\n' > b.bed; bedtools intersect -a a.bed -b b.bed
```

기본 BED 출력에서 chr1의 15~20 구간이 표시된다. BED 좌표 체계와 다른 형식의 좌표 체계를 혼동하지 않는다.



**겹침의 의미 선택**

```bash
bedtools intersect -a a.bed -b b.bed -wa
bedtools intersect -a a.bed -b b.bed -wo
```

`-wa`는 겹침이 있는 원본 A 구간을 출력하고 `-wo`는 두 구간과 겹친 길이를 출력한다. 앞의 예에서 겹친 길이는 5이다. BED는 0-based, half-open 좌표이므로 [10,20)과 [15,25)의 교집합은 [15,20)이다. 서로 다른 genome assembly의 좌표는 직접 비교하지 않는다. 도구 미설치 환경에서는 계산상 예상 결과로 취급한다.

### mamba — Conda 계열 환경 및 패키지 관리 {#cmd-mamba}

환경의 의존성을 해결하고 패키지를 관리한다. conda와 비슷한 인터페이스를 제공하지만 구현과 버전별 차이가 있다.

**예제**

```bash
mamba env list
```

현재 관리되는 환경을 조회한다. 새 환경 생성과 설치는 저장소 및 버전 정책을 확인한 후 진행한다.

### parallel — 여러 독립 작업의 병렬 실행 {#cmd-parallel}

GNU Parallel은 입력 항목마다 명령을 실행할 수 있다. -j는 동시 작업 수, -k는 입력 순서대로 출력을 유지하는 옵션이다.

**예제**

```bash
printf '%s\n' A B C | parallel -k -j 2 echo {}
```

A, B, C가 순서대로 출력된다. CPU뿐 아니라 메모리와 I/O 사용량에 맞춰 작업 수를 제한한다.



**작업 단위와 출력 순서**

```bash
printf '%s\n' A B C | parallel -j 2 -k 'printf "%s\n" {}'
```

고정된 합성 입력에 대해 최대 두 작업을 동시에 실행한다. `-k`는 출력 순서를 보존할 뿐 작업의 실제 완료 순서를 강제하지 않는다. 파일명에 공백이나 줄바꿈이 있는 경우 입력 구분자와 인용 규칙을 확인한다. 병렬 작업의 결과 파일이 같은 경로에 기록되지 않도록 설계한다.

### snakemake — 파일 의존성 기반 Workflow 실행 {#cmd-snakemake}

Rule에 입력과 출력 파일 및 실행 작업을 정의하고 목표 파일을 만들기 위한 작업을 계획한다. -n은 실제 실행 없는 계획 조회이다.

**예제**

```bash
snakemake -n --cores 1
```

Snakefile이 있는 디렉터리에서 실행할 작업을 표시한다. 실제 Workflow 파일 및 실행 환경이 필요하다.



**최소 파일 의존성 실습**

다음 내용을 Snakefile로 저장한다.

```python
rule all:
    input: "result.txt"
rule greet:
    output: "result.txt"
    shell: "printf 'OpenWith\\n' > {output}"
```

```bash
snakemake -n --cores 1
snakemake --cores 1
cat result.txt
```

Dry run은 계획을 확인하고 실제 실행은 목표 파일을 만든다. 예상 결과는 OpenWith이다. 입력과 출력 파일에 기반한 재실행 판단을 이해하는 최소 예제이며 설치 환경 검증이 필요하다.

### nextflow — 데이터 흐름 기반 Workflow 실행 {#cmd-nextflow}

Process와 Channel을 이용하여 분석 단계를 조합한다. run은 Workflow 실행, -resume은 적절한 캐시가 있을 때 이전 결과 재사용에 이용한다.

**예제**

```bash
nextflow -version
```

설치 버전을 확인한다. 실제 main.nf 실행에는 Workflow와 Java 환경 및 필요한 의존성이 필요하다.


**최소 Workflow 실행**

다음 내용을 main.nf에 저장한다. DSL2와 로컬 실행 환경을 가정한다.

```groovy
process GREET {
    output:
    stdout
    script:
    """
    echo OpenWith
    """
}
workflow {
    GREET().view()
}
```

```bash
nextflow run main.nf
```

예상 출력에는 OpenWith가 포함된다. Process는 실행 단위를, Channel은 데이터 전달을 표현한다. 작업 디렉터리와 로그가 생성될 수 있으므로 실습 디렉터리에서 실행한다. `-resume`은 적절한 캐시와 작업 디렉터리가 남아 있을 때 사용한다. Java 및 Nextflow 설치 환경에서 별도 검증한다.

