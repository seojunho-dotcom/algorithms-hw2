# 격자 지도 길찾기 알고리즘 비교: BFS · Dijkstra · A*

장애물이 있는 격자 지도(상·하·좌·우 이동, 칸 비용 1)에서 시작점→목표점 최단 경로를
BFS, Dijkstra, A*(맨해튼 거리)로 찾고, 탐색 효율을 실험으로 비교한다.

## 환경
- Python 3.10 이상 (3.12에서 확인)
- `pip install -r requirements.txt` (matplotlib, numpy — 그래프/시각화에만 필요)

## 실행 방법 (이 순서대로)
```bash
python demo.py          # 4x7 작은 지도에서 세 알고리즘 결과 확인
python benchmark.py     # 전체 실험 → results/results.csv, results/rejects.csv (약 10~30초)
python plot.py          # 그래프 → results/fig_*.png
python visualize.py     # 탐색 확장 시각화 → results/expansion_*.png
```
옵션: `python benchmark.py --maps 30 --reps 5 --seed 2026`

## 파일 구성
| 파일 | 역할 |
|---|---|
| `pathfinding.py` | 세 알고리즘 구현 (확장·생성 노드 수 카운터 포함) |
| `maps.py` | 시드 고정 지도 생성기 (무작위 벽, 미로, 빈 지도, U자 함정) |
| `benchmark.py` | 실험 실행, 정확성 검증, CSV 저장 |
| `plot.py` / `visualize.py` | 그래프 / 탐색 확장 이미지 |
| `demo.py` | 작은 예제 |

## 실험 설계
- 무작위 지도: 크기 20/50/100 × 장애물 15/25/35% × 조건별 30개 지도(시드 기록)
- 구조적 지도: 미로(21/51/101, 각 30개), 빈 지도, U자 함정(20/50/100)
- 시작·목표: 무작위 지도는 맨해튼 거리 ≥ N 인 빈 칸 둘, 도달 불가 지도는 버리고 다시 생성(횟수는 `rejects.csv`)
- 세 알고리즘에 같은 그래프·시작·목표를 사용하고, 경로 비용이 다르면 오류로 중단

## 측정 정의
- `expanded`: 큐/힙에서 꺼내 확장한 노드 수 (목표를 꺼낸 것 포함, Dijkstra·A*의 오래된 항목은 제외)
- `generated`: 큐/힙에 넣은 횟수 (시작 노드 포함)
- `time_us`: 알고리즘 호출 시간의 중앙값(5회 반복, 워밍업 1회, GC 끔). 그래프 생성 시간 제외
- A* 동점 처리: f가 같으면 h가 작은 쪽 먼저

## 재현성
시드 = `2026 + 크기*10000 + 장애물%*100 + 지도번호`. 같은 시드면 같은 지도가 나온다.
시간(`time_us`)은 컴퓨터마다 다르므로, 보고서에는 실행 환경(CPU, OS, Python 버전)을 적을 것.
