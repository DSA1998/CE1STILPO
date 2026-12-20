# Stilpo 인수인계 (필수 정보)

## 목표
- TCEC 4K 규칙 엔진: `sh 런처 + LZMA 압축 소스` 합계 **4096바이트 이하**. C++23, UCI, 폰더링 없음, **Lazy SMP 필수**(TCEC).
- 상대: ice4 (v6.1, fabe3b1), 4ku (917a087). 대국: 15초+0.15초, 오프닝 `tools/book.epd`.
- 마지막 측정: 4ku −40 ±40, ice4 −175 ±43 (이후 개선 반영 전).

## 저장소 규칙 (사용자 지정)
- 브랜치 `master` 하나. master = 최신 개발 소스만. 바이너리는 GitHub Releases에만 (태그 `vX.Y`, 파일명 `stilpo-4k-X.Y-*`). 릴리스 업로드는 사용자가 직접.
- 커밋: 작성자 `DSA1998 <DSA1998@users.noreply.github.com>`, 메시지 `update`, Co-Authored-By 등 AI 표기 없음.
- 커밋 전 `git fetch` + merge (사용자가 GitHub에서 README를 직접 고침), 푸시 후 HEAD == origin/master 확인.
- 성능이 확정되면 사용자에게 "버전 이름"(예: Stilpo 4K 1.1)을 알리고 `src/stilpo-4k/release.sh 1.1` 결과 zip을 전달.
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
1. `tools/experiments/cho2.patch` (잡는 수 히스토리 정렬, +17B). 같은 원리의 55B 버전이 **+39 ±25 (SPRT 통과)** → cho2로 재확인 후 채택.
2. `fu.patch` (follow-up 히스토리, +24B), `ucl.patch` (보정값 클수록 LMR 감소↓, 독자), `hdv.patch` (보조 스레드별 LMR 기본값 다양화, 3T 대 3T로 시험) — 미측정. ucl 60판 +6 ±58.
3. 1T 손실 회복: Kogge-Stone 전환으로 nps −14% → 탐색·시간 상수 SPSA 재튜닝.
4. 바이트가 생기면: 자식 노드 TT 프리페치(+3.7% 속도, 27B), 퀸 공격 중복 제거(+3%, 23B).
- 이미 기각된 것과 근거·전체 기록: `tools/ROADMAP.md` (9~11장).

## 엔진 구조 요약
비트보드(수 둘 때마다 보드 뒤집기), Kogge-Stone 슬라이더, PVS+aspiration, IIR, RFP, NMP, futility, LMP, killer/history/1수 연속 히스토리, 보정 히스토리 2종(재료+폰; 폰 쪽 제거 시 −47), TT에 정적평가 캐시, log LMR(+늦은 잡는 수 1수 감소), 평가 137개 파라미터(Texel 튜닝, 문자열에 압축 저장). SMP: thread_local 탐색 상태 + 공유 TT, `Threads` 옵션 1~999.
- 일부 옛 도구(suite2.py, tune6.py)는 클라우드 임시 경로가 하드코딩돼 있음: 쓰기 전에 경로 수정.
