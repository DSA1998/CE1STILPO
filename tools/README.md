# 개발 도구

엔진 개선 실험에 쓰는 스크립트. 일부 경로는 개발 컨테이너 기준이라 그대로 쓰려면 경로를 맞춰야 한다.

| 파일 | 용도 |
|---|---|
| `match.py` | 두 엔진 대국 (`A B pairs base inc conc offset`, 오프닝은 `book.epd`, `JOURNAL=파일` 로 재시작 후 이어서) |
| `spsa.py`, `spsa4_params.json` | 탐색 상수 SPSA 튜닝 |
| `tune6.py` | Texel 튜닝 (TRACE 빌드로 평가 항목 추출, 데이터는 `dataset/tuning/`) |
| `relabel5.py`, `gendata2.py` | 튜닝 데이터 생성·Stockfish 재라벨 |
| `suite2.py`, `adddev.py` | 테스트 스위트 측정, DEV 빌드 훅 추가 |
| `golf/` | 4096바이트 맞추기: 압축 크기 측정(`csz.sh`), 동작 동일성 검사(`check.sh`), 치환 탐색, SPSA 결과 반영 |
