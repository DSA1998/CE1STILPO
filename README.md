# Stilpo

C++23, Code Golf.

| Edition  | Size Limit | Opponent | Status |
|---|---|---|---|
| **Stilpo 2K** | 2048bytes | Micro-Max 4.8 | 평균 +58.5ELO (95%: -39.2~+166.5)) |
| **Stilpo 4K** | TCEC 4K 규칙: LZMA (xz .lzma format, LZMA1) -> 4096bytes | ice4, 4ku | Improving(4053bytes) |

## 폴더 구성

```
engine/              사전 빌드된 바이너리
  stilpo-4k-1.0/     4K v1.0 release, frozen (Windows EXEs, stilpo4k, checksums, notes)
  stilpo4k           4K latest dev build, rebuilt on every accepted improvement (from src/stilpo-4k/build.sh)
src/                 Source code
  stilpo-2k/         2KB: stilpo.cpp (2044B), stilpo-readable.cpp
  stilpo-4k/         4K: stilpo.cpp (readable), stilpo.min.cpp (minified, pre-LZMA), build scripts
dataset/             Tuning/test data & scripts (dataset/README.md)
```

> **`engine/stilpo4k` vs `engine/stilpo-4k-1.0/stilpo4k`**: both are the 4K (4096-byte) Linux build.
> `stilpo-4k-1.0/` is the 1.0 release and never changes. `engine/stilpo4k` is the latest development build
> and is replaced whenever an improvement passes testing. Right now they are byte-identical (no change since 1.0).

## Download

For Windows pick the exe matching your CPU in engine/stilpo-4k-1.0/

| File |  CPU |
|---|---|
| `stilpo-4k-windows-x86-64-bmi2.exe` | 권장 Intel Haswell(2013) 이후, AMD Zen 3(Ryzen 5000) 이후 |
| `stilpo-4k-windows-x86-64-avx2.exe` | AMD Zen 1/2 (Ryzen 1000~3000): 소프트웨어 PEXT |
| `stilpo-4k-windows-x86-64-sse41-popcnt.exe` | 미해당 구형 CPU |
| `stilpo-4k-windows-x86-64.exe` | 모든 64비트 x86 CPU |

exe는 추가 DLL이 필요 없으며 `Threads` 옵션(Lazy SMP, 기본 1)을 지원
`stilpo4k` 는 Linux용 4096바이트 빌드로 실행하면 스스로 압축을 풀고 컴파일한다 (`xz`, C++23 `g++` 필요)

## 빌드

```sh
# 2K
g++ -std=c++23 -O2 -o stilpo src/stilpo-2k/stilpo.cpp

# 4K: 일반 빌드 (BMI2 CPU)
g++ -std=c++23 -O3 -march=native -o stilpo src/stilpo-4k/stilpo.cpp
# 4K: 멀티스레드
g++ -std=c++23 -O3 -march=native -pthread -DSMP -o stilpo src/stilpo-4k/stilpo.cpp

# 4096바이트 릴리스 → engine/stilpo4k
src/stilpo-4k/build.sh
# Windows exe 4종 → src/stilpo-4k/dist/ (g++-mingw-w64-x86-64-posix 필요)
src/stilpo-4k/release.sh
```

`stilpo-2k/stilpo.cpp` 에는 출력할 수 없는 바이트가 문자열 안에 들어 있으니 파일을 그대로 컴파일해야 한다.

## Stilpo 4K 구조

- **board**: Bitboard, 수를 둘 때마다 판을 뒤집어 항상 둘 차례 쪽 기준으로 계산하고 슬라이더 공격은 PEXT 표로 조회
- **Search**: PVS, 반복심화 열망창(AW) TT(정적평가캐시) Nullmove RFP 레이저링 퓨틸리티 LMP
  로그 기반 LMR(히스토리·킬러·체크) IIR 킬러히스토리·연속히스토리 보정히스토리(재료·폰) 체크연장 반복검출
  탐색 상수는 SPSA로 튜닝
- **EVAL**: 테이퍼드 HCE 기물 위치표 이동성 폰구조 통과폰 킹안전 위협 공간 ㅣ Stockfish 평가 라벨로 Texel 튜닝
- **UCI**: `position startpos/fen ... moves`, `go wtime/btime/winc/binc/movetime`.
- **4K 소스 3단계**: `stilpo.cpp`(읽기용 본 소스, 약 20KB, 개선은 여기서) → `stilpo.min.cpp`(8032바이트 축약본) → LZMA 압축되어 `engine/stilpo4k` 5번째 줄부터. 풀어 보기: `sed 1,4d engine/stilpo4k | unxz`
- **4096바이트 압축**: `minify.py` 가 소스를 줄이고(이름 배치는 `names.txt` 에 저장),
  `build.sh` 가 lzma 설정을 전수 탐색한 뒤 스트림 끝 바이트를 잘라 `launcher.sh` 뒤에 붙인다
- **Lazy SMP**: TT는 공유하고 히스토리·킬러·반복 스택은 스레드마다 따로 둔다. 4096바이트 빌드에는 넣지 않는다
- **`softpext.h`**: BMI2 X, PEXT -> SLOW CPU용 소프트웨어 PEXT (exe 빌드에서 사용)

## 대국 조건

엔진 하나당 코어 1개, 폰더링 없음, 검증 시간 15초+0.15초. 상대는 TCEC 4K 엔진 ice4, 4ku.
최근 측정(200판씩): 4ku 상대 −40 ±40 Elo, ice4 상대 −175 ±43 Elo.

(supported by OPUS5.5)
