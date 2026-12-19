## Stilpo 4K 1.0

C++23 UCI 체스 엔진. 4096바이트 TCEC 4K 규격 빌드(`stilpo4k`)와 같은 소스로 만든 Windows 실행 파일입니다.

### 다운로드할 파일

| 파일 | 대상 CPU |
|---|---|
| `stilpo-4k-windows-x86-64-bmi2.exe` | **권장.** Intel Haswell(2013) 이후, AMD Zen 3(Ryzen 5000) 이후. 가장 빠름 |
| `stilpo-4k-windows-x86-64-avx2.exe` | AMD Zen 1 / Zen 2(Ryzen 1000~3000). 이 CPU들은 PEXT 명령이 느려서 소프트웨어 PEXT를 씀 |
| `stilpo-4k-windows-x86-64-sse41-popcnt.exe` | 위에 해당하지 않는 구형 CPU(POPCNT 지원) |
| `stilpo-4k-windows-x86-64.exe` | 모든 64비트 x86 CPU |
| `stilpo4k` | 4096바이트 TCEC 4K 규격 빌드(Linux, `xz`와 C++23 `g++` 필요) |

어떤 걸 받을지 모르겠으면 `bmi2`를 먼저 써 보고, 실행이 안 되면 아래 파일로 내려가면 됩니다.

### 기능
- UCI: `position startpos/fen ... moves`, `go wtime/btime/winc/binc/movetime`
- `Threads` 옵션(Lazy SMP, 기본 1)
- 탐색: PVS, 반복 심화, 어스피레이션 윈도, TT(정적 평가 캐시), 널 무브, RFP, 레이저링, 퓨틸리티, LMP, 로그 기반 LMR, IIR, 킬러·히스토리·연속 히스토리, 보정 히스토리(재료·폰)
- 평가: 테이퍼드 HCE(기물 위치표, 이동성, 폰 구조, 통과 폰, 킹 안전, 위협), Stockfish 평가 라벨로 Texel 튜닝

### 빌드
정적 링크(`-O3 -flto`)라 추가 DLL이 필요 없습니다. 소스에서 직접 빌드하려면 `src/stilpo-4k/release.sh`를 쓰세요.
