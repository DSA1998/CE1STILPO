# Stilpo 인수인계 (필수 정보)

## 목표
- TCEC 4K 규칙 엔진: `sh 런처 + LZMA 압축 소스` 합계 **4096바이트 이하**. C++23, UCI, 폰더링 없음, **Lazy SMP 필수**(TCEC).
- 상대: ice4 (v6.1, fabe3b1), 4ku (917a087). 대국: 15초+0.15초, 오프닝 `tools/book.epd`.
- 마지막 측정: 4ku −40 ±40, ice4 −175 ±43 (이후 개선 반영 전).

## 저장소 규칙 (사용자 지정)
### GitHub와 작업 상태는 항상 같게
- 세션 시작 시: `git fetch origin && git merge origin/master` (사용자가 GitHub에서 README 등을 직접 고침).
- 저장소 파일을 바꿀 때마다 바로 커밋하고 푸시. 로컬에만 있는 변경을 남겨 두지 않음.
- 푸시 후 확인: `git fetch origin` 뒤 `git rev-parse HEAD` == `git rev-parse origin/master`, `git status` 깨끗함.
- 푸시가 거부되면 force 하지 말고 fetch, merge(사용자 수정 유지) 후 다시 푸시.
- 커밋: 작성자 `DSA1998 <DSA1998@users.noreply.github.com>`, 메시지 `update`, Co-Authored-By 등 AI 표기 없음. 브랜치는 `master` 하나.
- 실험용 임시 파일(변형 소스, 바이너리, 대국 로그)은 저장소 밖에 둠. 결과는 `tools/ROADMAP.md` 11장 표에 기록해 커밋.

### 릴리스는 사용자가 올림
- 바이너리는 GitHub Releases에만 둠. 저장소(master)에는 바이너리 릴리스 파일을 커밋하지 않음 (`src/stilpo-4k/stilpo4k` 4K 결과물만 예외).
- 성능이 확정되면: 사용자에게 버전 이름(예: "Stilpo 4K 1.1")을 알리고, `src/stilpo-4k/release.sh 1.1` 로 만든 `dist/stilpo-4k-1.1/` 의 zip을 전달. 태그(`v1.1`)와 Releases 업로드는 사용자가 직접 함. README의 버전 표는 그때 함께 갱신.

### 메인 파일 트리 (이 구조 유지)
```
CLAUDE.md                 인수인계 / 작업 규칙 (이 파일)
README.md                 소개, 버전 표, 다운로드 안내 (사용자가 직접 수정하기도 함, 덮어쓰지 말 것)
src/stilpo-4k/            현재 개발 대상 (4K)
  stilpo.cpp              가독 소스: 유일한 원본, 직접 수정하는 파일
  minify.py, names.txt    축소기와 변수 이름 표
  launcher.sh, build.sh   4K 런처, 빌드(+ smoke 확인)
  release.sh              릴리스 묶음 생성 (dist/ 는 .gitignore)
  stilpo.min.cpp, stilpo4k  빌드 결과 (stilpo.cpp 바꿀 때마다 build.sh 로 다시 만들어 같이 커밋)
src/stilpo-2k/            끝난 2KB 버전 (수정하지 않음)
tools/                    대국·튜닝·축약 도구, ROADMAP.md(계획·근거·결과 기록), experiments/(대기 중 패치)
dataset/                  튜닝 데이터, 아카이브 (큰 파일, 필요할 때만 손댐)
```
- 새 파일은 위 분류에 맞는 폴더에만 추가. 루트에는 CLAUDE.md, README.md, .gitignore 외에 두지 않음.

### 기타
- 보고는 한국어로 짧게.

## 빌드 (Linux/WSL: g++ C++23, xz, python3 필요)
- `src/stilpo-4k/stilpo.cpp` 가독 소스 (유일한 원본). `build.sh` → `stilpo.min.cpp`, `stilpo4k`(4K 결과물) 생성 + 실제 실행 확인(smoke).
- 크기만 빠르게: `tools/golf/csz.sh 파일.cpp` (압축 크기; 릴리스 ≈ 이 값 + 약 100).
- 축소기 주의: 새 키워드/라이브러리 이름은 `minify.py` KEEP 목록에 추가해야 함. 반드시 `build.sh`의 smoke 통과 확인.
- 현재 master: **4067B** (여유 29B).

## 실험 방법
- 변형 빌드: `g++ -std=c++23 -O3 -march=native -pthread -w -o e_X X.cpp`
- 대국: `SPRT=0,15 JOURNAL=x.j python3 tools/match.py e_A e_B 200 15 0.15 <동시대국수> <오프닝시작번호>` (200쌍=400판; SPRT 통과 시 조기 종료; JOURNAL로 중단 후 재개).
  - 제거(바이트 확보) 시험은 `SPRT=-15,0`. SMP 시험은 `OPT_A="setoption name Threads value 3"` 등.
- 400판 = ±23 Elo 정도 → 15 Elo 미만은 판별 불가.
- 동작 보존 축약 확인: `-DDEV` 빌드로 `tools/bench.uci` (고정 노드 `go nodes`) 출력의 bestmove/info nodes 해시가 변경 전후 같아야 함. 예: `(cat tools/bench.uci; echo quit) | ./d_X | grep -E "bestmove|info nodes" | md5sum`.
- SPSA: `tools/mktun.py stilpo.cpp tun.cpp` → 컴파일 → `tools/spsa.py e_tun tools/spsa4_params.json 1600 8 0.08 4 state.json`.

## 다음 할 일 (우선순위)
0. (12-20) cho2 −79 ±43, cho3 +7 ±25로 잡는 수 히스토리 계열 보류. ucl까지 3회 연속 기각 → 먼저 ice4·4ku 상대로 진 판을 분류하는 분석(코드 변경 없음)부터. 근거는 ROADMAP 1장.
   - a1(분류): 진 판 58%(ice4)/74%(4ku)가 "완만·봄" → 평가 쪽. a2: 통과 폰·기동력·국면 단계 과대평가 신호가 있으나 선택 편향과 구분 안 됨. a3: 설계 실패(무효). **다음: a4 재설계(ROADMAP a3 결과 아래 조건)**. 기록 대국 데이터는 GCP gomo-a `~/exp/a1/*.jsonl`(저장소 밖).
   - GCP: gomo-a(t2d-standard-16, 스팟, us-central1-a), IAP SSH(`--tunnel-through-iap --ssh-flag="-T"`). 상대 엔진은 `~/opp/ice4/ice4-ob`, `~/opp/4ku/4ku`에 빌드해 둠.
1. ~~cho2.patch~~ 기각 (ROADMAP b35, b36).
2. `fu.patch` (follow-up 히스토리, +24B), `hdv.patch` (보조 스레드별 LMR 기본값 다양화, 3T 대 3T로 시험) — 미측정. (ucl.patch는 200판 −16 ±34로 기각.)
3. 1T 손실 회복: Kogge-Stone 전환으로 nps −14% → 탐색·시간 상수 SPSA 재튜닝.
4. 바이트가 생기면: 자식 노드 TT 프리페치(+3.7% 속도, 27B), 퀸 공격 중복 제거(+3%, 23B).
- 이미 기각된 것과 근거·전체 기록: `tools/ROADMAP.md` (9~11장).

## 엔진 구조 요약
비트보드(수 둘 때마다 보드 뒤집기), Kogge-Stone 슬라이더, PVS+aspiration, IIR, RFP, NMP, futility, LMP, killer/history/1수 연속 히스토리, 보정 히스토리 2종(재료+폰; 폰 쪽 제거 시 −47), TT에 정적평가 캐시, log LMR(+늦은 잡는 수 1수 감소), 평가 137개 파라미터(Texel 튜닝, 문자열에 압축 저장). SMP: thread_local 탐색 상태 + 공유 TT, `Threads` 옵션 1~999.
- 일부 옛 도구(suite2.py, tune6.py)는 클라우드 임시 경로가 하드코딩돼 있음: 쓰기 전에 경로 수정.
