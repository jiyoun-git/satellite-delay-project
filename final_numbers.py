import pandas as pd

C = 299792.458  # 광속 (km/s)

# ── 0. 6주차 분석 결과 불러오기 (analyze.py -> add_distance.py가 만든 파일) ──
df = pd.read_csv("avg_with_distance.csv")
cdn_suspects = ["nus.edu.sg", "sorbonne-universite.fr", "auckland.ac.nz",
                "utoronto.ca", "mit.edu"]

rows = []  # (구분, 항목, 값)  -> 마지막에 final_numbers.csv로 저장


def add(section, item, value):
    rows.append((section, item, value))
    print(f"  {item}: {value}")


def fmt(sec):
    if sec < 1:
        return f"{sec * 1000:,.1f} ms"
    if sec < 60:
        return f"{sec:,.2f} 초"
    return f"{sec / 60:,.1f} 분"


# ── 1. 측정 요약 ──
print("[1] 지구 안 측정 요약")
ok = df.dropna(subset=["avg_time_ms"])
add("측정", "측정 대상 서버 수", len(df))
add("측정", "측정 성공 서버 수", len(ok))
add("측정", "측정 실패 서버", ", ".join(df[df["avg_time_ms"].isna()]["server"]))

domestic = ok[ok["country"] == "한국"]
overseas = ok[ok["country"] != "한국"]
overseas_clean = overseas[~overseas["server"].isin(cdn_suspects)]
for name, g in (("국내", domestic), ("해외 전체", overseas), ("해외 (CDN 의심 제외)", overseas_clean)):
    add("지구 안", f"{name} 평균 ({len(g)}곳)", f"{g['avg_time_ms'].mean():,.1f} ms")
add("지구 안", "가장 느린 서버", f"{ok.loc[ok['avg_time_ms'].idxmax(), 'server']} "
    f"({ok['avg_time_ms'].max():,.1f} ms)")

# ── 2. 거리와 연결 시간의 관계 (광속 한계선 기준) ──
print("\n[2] 거리와 연결 시간")
# 광섬유 속도(광속의 2/3) 기준 왕복 최소 시간: 거리 x 2 / (200,000 km/s)
ok = ok.assign(min_possible_ms=ok["distance_km"] * 2 / (C * 2 / 3) * 1000)
fast = ok[ok["avg_time_ms"] < ok["min_possible_ms"]]
add("거리", "광속 한계선보다 빠른 서버(CDN 의심)", ", ".join(fast["server"]))
normal = ok[~ok["server"].isin(fast["server"])]
add("거리", "상관계수 (정상 서버 %d곳)" % len(normal),
    f"{normal['distance_km'].corr(normal['avg_time_ms']):.2f}")
no_cairo = normal[normal["server"] != "cu.edu.eg"]
add("거리", "상관계수 (카이로까지 제외 %d곳)" % len(no_cairo),
    f"{no_cairo['distance_km'].corr(no_cairo['avg_time_ms']):.2f}")

# ── 3. 우주 구간 RTT와 handshake 시간 ──
print("\n[3] 위성·달·화성 RTT와 handshake 시간")
space = {
    "저궤도 위성 (550 km)": 550 * 4 / C,
    "정지궤도 위성 (35,786 km)": 35786 * 4 / C,
    "달 (371,236 km)": 371_236 * 2 / C,
    "화성 가까울 때 (56,909,620 km)": 56_909_620 * 2 / C,
    "화성 멀 때 (400,190,463 km)": 400_190_463 * 2 / C,
}
for name, rtt in space.items():
    add("우주", name, f"RTT {fmt(rtt)} / 서버 1.5 RTT {fmt(rtt * 1.5)}")

# ── 4. 기본 SYN 재전송 설정에서의 연결 가능 여부 ──
print("\n[4] 기본 설정(초기 RTO 1초, 재시도 6회, 127초 포기)에서의 결과")


def min_retries(rtt):
    n = 0
    while 2 ** (n + 1) - 1 < rtt:   # 포기 시각 = 2^(n+1) - 1 초
        n += 1
    return n


cases = {"지구 안 가장 느린 서버": ok["avg_time_ms"].max() / 1000, **space}
for name, rtt in cases.items():
    if rtt > 127:
        result = f"연결 실패, 성공하려면 재시도 최소 {min_retries(rtt)}회"
    elif rtt > 1:
        result = "연결 성공, 불필요한 재전송 발생"
    else:
        result = "연결 성공, 재전송 없음"
    add("재전송", name, f"RTT {fmt(rtt)} -> {result}")

pd.DataFrame(rows, columns=["구분", "항목", "값"]).to_csv("final_numbers.csv", index=False, encoding="utf-8-sig")
print("\n완료. final_numbers.csv로 저장됨 (보고서에 넣을 수치의 기준표)")
