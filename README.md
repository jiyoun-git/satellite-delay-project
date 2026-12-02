# 지구-우주 통신 지연과 TCP 3-way Handshake 시각화

충북대학교 정보통신공학부 「인터넷 통신」 AI 활용 프로젝트 (김지연)

지구 안 인터넷의 실제 왕복 지연(RTT)을 측정하고, 위성·달·화성 통신의 지연을 계산해 TCP 3-way handshake가 어떻게 영향받는지 비교한 프로젝트입니다. 데이터가 계층을 오가는 과정과 지연이 생기는 위치는 OSI 7계층에 매핑해 정리했습니다.

## 핵심 결과

| 구간 | RTT | handshake(서버 기준 1.5 RTT) | 기본 SYN 재전송 설정에서의 결과 |
|---|---|---|---|
| 국내 5곳 평균(측정) | 23.5 ms | - | 성공 |
| 해외 18곳 평균(측정) | 246.1 ms | - | 성공 |
| 저궤도 위성 550 km (계산) | 7.3 ms | 11.0 ms | 성공 (재전송 없음) |
| 정지궤도 위성 35,786 km (계산) | 477.5 ms | 716.2 ms | 성공 (재전송 없음) |
| 달 (계산) | 2.48 s | 3.71 s | 성공 (불필요한 재전송 발생) |
| 화성 최근접 (계산) | 6.3 min | 9.5 min | 연결 실패 |
| 화성 최원 (계산) | 44.5 min | 66.7 min | 연결 실패 |

- 측정값은 전파·전송·처리·큐잉 지연이 모두 섞인 값이고, 위성·달·화성 값은 광속으로 계산한 이론상 최소값입니다.
- 서울 기준 거리와 연결 시간의 상관계수는 정상 서버 18곳에서 0.39, 가장 느린 카이로 서버를 제외한 17곳에서 0.77입니다.
- 광속 한계선보다 빠르게 측정된 서버 5곳(nus.edu.sg, sorbonne-universite.fr, auckland.ac.nz, utoronto.ca, mit.edu)은 CDN 응답으로 의심해 이상치로 분류했습니다.
- 기본 설정(SYN 재전송 6회, 초기 RTO 1초)에서는 화성 연결이 실패하며, 이는 TCP가 긴 지연 환경에 맞게 설계되지 않았음을 보여주는 결과입니다.

## 폴더 구성

### 지구 안 RTT 측정과 거리 분석
| 파일 | 설명 |
|---|---|
| `measure.py` | 서버 1곳의 TCP 연결 시간 측정 (4주차) |
| `measure_all.py` | 서버 25곳 × 5회 반복 측정, `rtt_results.csv`로 저장 |
| `rtt_results.csv` | 측정 원본 데이터 |
| `analyze.py` | 서버별 평균 연결 시간 계산 → `avg_by_server.csv` |
| `add_distance.py` | 서울 기준 거리(하버사인) 추가 → `avg_with_distance.csv` |
| `plot_scatter.py` | 거리-시간 산점도와 광속 한계선 → `distance_vs_time.png` |
| `plot_map.py` | 세계 지도 시각화 → `distance_map.html` |

### 우주 통신 지연 계산
| 파일 | 설명 |
|---|---|
| `satellite_delay.py` | 저궤도·정지궤도 위성 RTT 계산 |
| `satellite_elevation.py` | 위성 고도각에 따른 거리 변화 |
| `moon_delay.py` | skyfield로 달까지 거리와 지연 계산 |
| `mars_delay.py` | skyfield로 화성까지 거리와 지연 계산 |
| `de421.bsp` | skyfield가 사용하는 천체 위치 데이터 |

### TCP handshake 분석과 종합 비교
| 파일 | 설명 |
|---|---|
| `handshake_time.py` | 구간별 handshake 1회 완료 시간 계산 |
| `syn_retransmit.py` | SYN 재전송(지수 백오프) 시뮬레이션과 필요 재시도 횟수 계산 |
| `handshake_compare.py` / `.png` | handshake 시간 비교 그래프 |
| `overall_compare.py` / `.png` | 지구·위성·달·화성 지연 종합 비교(로그 스케일) |
| `OSI_지연_매핑.png` | 지연 종류를 OSI 계층에 매핑한 다이어그램 |
| `final_numbers.py` / `.csv` | 보고서에 쓰는 최종 수치를 한 번에 출력하는 기준표 |

## 실행 방법

```
pip install pandas numpy matplotlib plotly skyfield
```

거리 분석은 아래 순서대로 실행합니다. 앞 단계가 만든 파일을 뒤 단계가 읽습니다.

```
python analyze.py
python add_distance.py
python plot_scatter.py
python plot_map.py
```

우주 통신과 handshake 분석은 서로 독립적으로 실행할 수 있습니다.

```
python satellite_delay.py
python moon_delay.py
python mars_delay.py
python handshake_time.py
python syn_retransmit.py
python handshake_compare.py
python overall_compare.py
python final_numbers.py
```

## 주의사항

- `measure_all.py`를 다시 실행하면 `rtt_results.csv`가 덮어써져 보고서에 쓴 수치가 바뀝니다. 최종 수치는 현재 `rtt_results.csv` 기준으로 확정했습니다.
- 중간 보고서의 지구 안 수치는 5주차 측정값 기준이고, 10주차 이후와 최종 보고서는 재측정한 값 기준이라 일부 값이 다릅니다.
- `de421.bsp`(약 16 MB)는 `.gitignore`에 포함되어 저장소에는 올리지 않습니다. skyfield가 처음 실행할 때 자동으로 내려받습니다.
- 도쿄(u-tokyo.ac.jp)와 베이징(tsinghua.edu.cn) 서버는 측정에 실패해 분석에서 빠져 있습니다.

## 한계

- 서버 수가 적고(성공 23곳) 한 시점의 재측정 결과라 통계적 유의성까지는 따지지 않았습니다.
- 위성·달·화성 값은 전송·처리·큐잉 지연을 뺀 전파 지연만의 이론 최소값입니다.
- CDN 판별은 광섬유 속도를 광속의 2/3로 본 이론 최소 시간에 기댄 추정입니다.
