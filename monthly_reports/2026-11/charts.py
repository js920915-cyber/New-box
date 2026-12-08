"""Build two portrait comparisons and two landscape monthly graphics."""

import os
import re
import sys
import tempfile
from pathlib import Path

cache = Path(tempfile.gettempdir()) / "rsports-matplotlib-cache"
cache.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(cache))
os.environ.setdefault("XDG_CACHE_HOME", str(cache))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle


FONT_DIR = Path(__file__).resolve().parents[2] / "templates" / "fonts"
FONT_MEDIUM = FONT_DIR / "RCardnews-W500.ttf"
FONT_BOLD = FONT_DIR / "RCardnews-W700.ttf"
for font_path in (FONT_MEDIUM, FONT_BOLD):
    if not font_path.is_file():
        raise FileNotFoundError(f"한글 폰트를 찾지 못했습니다: {font_path}")
    font_manager.fontManager.addfont(str(font_path))
MEDIUM = font_manager.FontProperties(fname=str(FONT_MEDIUM))
BOLD = font_manager.FontProperties(fname=str(FONT_BOLD))
plt.rcParams["font.family"] = MEDIUM.get_name()
plt.rcParams["axes.unicode_minus"] = False

NAVY = "#172D4B"
INK = "#20334E"
MUTED = "#66788D"
BG = "#F8FAFE"
WHITE = "#FFFFFF"
BLUE = "#3768A7"
ORANGE = "#E59A36"
TEAL = "#168C86"
TRACK = "#E8EDF3"
def table(markdown, heading):
    match = re.search(rf"(?ms)^## {re.escape(heading)}(?=\s|$).*?(?=^## |\Z)", markdown)
    if not match:
        raise ValueError(f"문서에서 '{heading}' 표를 찾지 못했습니다.")
    lines = [line for line in match.group().splitlines() if line.startswith("|") and not line.startswith("|---")]
    return [[cell.strip().replace("**", "") for cell in line.strip("|").split("|")] for line in lines]


def number(value):
    return int(value.replace(",", ""))


def period(markdown):
    match = re.search(r"(?m)^# (\d{4})년 (\d{1,2})월", markdown)
    if not match:
        raise ValueError("첫 제목에 'YYYY년 M월'을 적어 주세요.")
    return f"{match.group(1)}년 {int(match.group(2))}월"


def label(fig, x, y, value, size=15, color=INK, weight="normal", ha="left", va="center"):
    fig.text(x, y, str(value), fontsize=size, color=color, fontproperties=BOLD if weight == "bold" else MEDIUM, ha=ha, va=va)


def card(fig, x, y, w, h, color=WHITE, radius=0.018, edge=None):
    fig.add_artist(FancyBboxPatch((x + 0.003, y - 0.006), w, h,
                   boxstyle=f"round,pad=0,rounding_size={radius}", linewidth=0,
                   facecolor="#DDE6F2", alpha=0.45, transform=fig.transFigure, zorder=0))
    fig.add_artist(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle=f"round,pad=0,rounding_size={radius}",
            linewidth=1 if edge else 0,
            edgecolor=edge or color,
            facecolor=color,
            transform=fig.transFigure,
            zorder=1,
        )
    )


def block(fig, x, y, w, h, color):
    fig.add_artist(Rectangle((x, y), w, h, linewidth=0, facecolor=color, transform=fig.transFigure, zorder=2))


def base(title, subtitle):
    fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=BG)
    card(fig, 0.040, 0.918, 0.200, 0.043, "#E9F2FF", 0.022)
    label(fig, 0.062, 0.940, subtitle, 13, BLUE, "bold")
    label(fig, 0.042, 0.860, title, 34, NAVY, "bold")
    block(fig, 0.042, 0.811, 0.070, 0.006, "#1767C5")
    return fig


def bar(fig, x, y, width, height, value, maximum, color):
    card(fig, x, y, width, height, TRACK, height / 2)
    if value:
        card(fig, x, y, width * value / maximum, height, color, height / 2)


def insight(fig, x, title, value, note, accent, tint):
    card(fig, x, 0.071, 0.288, 0.151, tint, 0.022)
    fig.add_artist(Circle((x + 0.038, 0.167), 0.021, transform=fig.transFigure,
                          facecolor=accent, alpha=0.16, edgecolor="none", zorder=2))
    label(fig, x + 0.028, 0.167, "●", 18, accent)
    label(fig, x + 0.075, 0.176, title, 14, INK, "bold")
    label(fig, x + 0.075, 0.127, value, 23, accent, "bold")
    label(fig, x + 0.075, 0.089, note, 11, MUTED)


def consultation_infographic(markdown, output):
    data = table(markdown, "5.")
    rows = [row for row in data[1:] if len(row) >= 3 and row[0] != "합계"]
    categories = [row[0] for row in rows]
    if len(rows) != 8 or "미분류" not in categories:
        raise ValueError("부위별 표에는 고정된 8개 범주가 필요합니다.")
    consult = [number(row[1]) for row in rows]
    registered = [number(row[2]) for row in rows]
    total_row = next((row for row in data[1:] if row[0] == "합계"), None)
    if total_row is None or (number(total_row[1]), number(total_row[2])) != (sum(consult), sum(registered)):
        raise ValueError("부위별 상담·등록 표의 합계가 다릅니다.")

    # 960 × 1104 px: two monthly cards fit side by side on a 16:9 slide.
    fig = plt.figure(figsize=(8, 9.2), dpi=120, facecolor=BG)
    card(fig, 0.038, 0.941, 0.280, 0.037, "#E9F2FF", 0.018)
    label(fig, 0.060, 0.959, f"{period(markdown)} 기준", 11, BLUE, "bold")
    label(fig, 0.960, 0.959, f"상담 {sum(consult)}건  ·  신규 등록 {sum(registered)}명", 11, BLUE, "bold", ha="right")
    label(fig, 0.040, 0.905, "부위별 상담·신규 등록", 25, NAVY, "bold")
    block(fig, 0.040, 0.868, 0.088, 0.004, "#1767C5")

    card(fig, 0.035, 0.287, 0.930, 0.553)
    label(fig, 0.064, 0.810, "부위", 11, MUTED, "bold")
    label(fig, 0.291, 0.810, "상담 / 신규 등록", 11, MUTED, "bold")
    label(fig, 0.943, 0.810, "상담 비중", 11, MUTED, "bold", ha="right")
    block(fig, 0.060, 0.790, 0.880, 0.0015, TRACK)
    maximum = max(consult)
    for i, (category, count, new) in enumerate(zip(categories, consult, registered)):
        y = 0.752 - i * 0.057
        if i % 2 == 0:
            card(fig, 0.049, y - 0.026, 0.902, 0.052, "#F4F7FC", 0.008)
        label(fig, 0.063, y, category, 15 if len(category) < 7 else 12, INK,
              "bold" if count == maximum else "normal")
        bar(fig, 0.291, y + 0.006, 0.402, 0.013, count, maximum, "#76B8FA")
        bar(fig, 0.291, y - 0.015, 0.402, 0.013, new, maximum, "#1267C7")
        label(fig, 0.704, y + 0.012, f"{count}건", 11, BLUE, "bold")
        label(fig, 0.704, y - 0.011, f"{new}명", 11, "#1267C7", "bold")
        card(fig, 0.809, y - 0.021, 0.126, 0.042, "#EAF3FF", 0.010)
        label(fig, 0.872, y, f"{count/sum(consult):.1%}", 13, BLUE, "bold", ha="center")
    block(fig, 0.050, 0.299, 0.900, 0.034, "#1767C5")
    label(fig, 0.066, 0.316, "합계", 12, WHITE, "bold")
    label(fig, 0.704, 0.316, f"{sum(consult)}건 / {sum(registered)}명", 12, WHITE, "bold")

    peak = max(range(len(rows)), key=lambda i: consult[i])
    peak_new = max(range(len(rows)), key=lambda i: registered[i])
    label(fig, 0.046, 0.251, "핵심 포인트", 17, NAVY, "bold")
    for x, tint in ((0.042, "#EAF3FF"), (0.354, "#E9F8F2"), (0.666, "#FFF3EA")):
        card(fig, x, 0.087, 0.292, 0.137, tint, 0.016)
    label(fig, 0.060, 0.194, "상담 완료", 11, INK, "bold")
    label(fig, 0.060, 0.143, f"{sum(consult)}건", 22, BLUE, "bold")
    label(fig, 0.060, 0.105, "동일인 후속 예약 제외", 9, MUTED)
    label(fig, 0.372, 0.194, "상담 최다 부위", 11, INK, "bold")
    label(fig, 0.372, 0.143, f"{categories[peak]} {consult[peak]}건", 18, TEAL, "bold")
    label(fig, 0.372, 0.105, f"전체 상담의 {consult[peak]/sum(consult):.1%}", 9, MUTED)
    label(fig, 0.684, 0.194, "신규 등록 최다", 11, INK, "bold")
    label(fig, 0.684, 0.143, f"{categories[peak_new]} {registered[peak_new]}명", 18, ORANGE, "bold")
    label(fig, 0.684, 0.105, "신규 등록은 잠정 집계", 9, MUTED)
    label(fig, 0.043, 0.046, "※ 상담과 신규 등록은 서로 다른 기준의 당월 집계로, 오른쪽은 상담 구성비입니다.", 9, MUTED)
    fig.savefig(output, dpi=120, facecolor=BG)
    plt.close(fig)


def trainer_infographic(markdown, output):
    data = table(markdown, "9.")
    categories = data[0][1:-1]
    rows = [row for row in data[1:] if len(row) == len(data[0]) and row[0] != "합계"]
    trainers = [row[0] for row in rows]
    if len(rows) != 6 or len(categories) != 7:
        raise ValueError("트레이너 카드 6개와 보유회원 범주 7개가 필요합니다.")
    values = [[number(value) for value in row[1:-1]] for row in rows]
    totals = [sum(row) for row in values]
    if any(number(row[-1]) != total for row, total in zip(rows, totals)):
        raise ValueError("담당자별 합계가 다릅니다.")
    total_row = next((row for row in data[1:] if row[0] == "합계"), None)
    column_sums = [sum(row[i] for row in values) for i in range(len(categories))]
    if total_row is None or [number(v) for v in total_row[1:]] != [*column_sums, sum(totals)]:
        raise ValueError("카테고리 합계가 다릅니다.")

    fig = base("트레이너별 보유회원 부위 현황", f"{period(markdown)} 기준")
    label(fig, 0.790, 0.864, f"보유회원 {sum(totals)}명  ·  담당 {len(trainers)}명", 16, BLUE, "bold")
    maximum = max(max(row) for row in values)
    xs = [0.042, 0.356, 0.670]
    ys = [0.473, 0.147]
    for index, (trainer, counts, total) in enumerate(zip(trainers, values, totals)):
        x, y = xs[index % 3], ys[index // 3]
        card(fig, x, y, 0.288, 0.290)
        label(fig, x + 0.020, y + 0.251, trainer, 19, INK, "bold")
        label(fig, x + 0.266, y + 0.251, f"{total}명", 21, BLUE, "bold", ha="right")
        block(fig, x + 0.018, y + 0.221, 0.250, 0.002, TRACK)
        major = max(range(len(counts)), key=lambda i: counts[i])
        for j, (category, count) in enumerate(zip(categories, counts)):
            yy = y + 0.195 - j * 0.026
            if j == major:
                card(fig, x + 0.010, yy - 0.012, 0.268, 0.024, "#EAF3FF", 0.006)
            label(fig, x + 0.019, yy, category, 11, INK, "bold" if j == major else "normal")
            bar(fig, x + 0.132, yy - 0.006, 0.092, 0.012, count, maximum, BLUE if j == major else "#8CACD8")
            label(fig, x + 0.263, yy, f"{count}명", 11, BLUE if j == major else INK, "bold", ha="right")

    card(fig, 0.042, 0.055, 0.916, 0.064, "#EBF2FC", 0.015)
    label(fig, 0.061, 0.086, "읽는 법", 13, BLUE, "bold")
    label(fig, 0.135, 0.086, f"각 막대는 동일한 눈금(최대 {maximum}명) · 진한 파랑은 해당 트레이너의 최다 부위", 13, INK)
    label(fig, 0.042, 0.026, "※ PDF 명단 기준 잠정 집계입니다. 표제와 명단의 인원 차이는 본문을 확인하세요.", 10, MUTED)
    fig.savefig(output, dpi=120, facecolor=BG)
    plt.close(fig)


def center_infographic(markdown, output):
    data = table(markdown, "9.")
    categories = data[0][1:-1]
    total_row = next((row for row in data[1:] if row[0] == "합계"), None)
    if total_row is None or len(categories) != 7:
        raise ValueError("센터 회원 카테고리 합계 행이 필요합니다.")
    values = [number(v) for v in total_row[1:-1]]
    total = number(total_row[-1])
    if sum(values) != total:
        raise ValueError("센터 회원 카테고리 합계가 다릅니다.")

    order = sorted(range(len(values)), key=lambda i: values[i], reverse=True)
    # Match the consultation card's 960 × 1104 px slide-friendly portrait ratio.
    fig = plt.figure(figsize=(8, 9.2), dpi=120, facecolor=BG)
    card(fig, 0.038, 0.941, 0.382, 0.037, "#E9F2FF", 0.018)
    label(fig, 0.059, 0.959, f"{period(markdown)} 기준 · PDF 명부 잠정", 11, BLUE, "bold")
    label(fig, 0.958, 0.959, f"보유회원 {total}명", 11, BLUE, "bold", ha="right")
    label(fig, 0.040, 0.905, "보유회원 부위별 현황", 25, NAVY, "bold")
    block(fig, 0.040, 0.868, 0.088, 0.004, "#1767C5")

    card(fig, 0.035, 0.287, 0.930, 0.553)
    label(fig, 0.063, 0.810, "순위", 11, MUTED, "bold")
    label(fig, 0.142, 0.810, "부위", 11, MUTED, "bold")
    label(fig, 0.395, 0.810, "보유회원 규모", 11, MUTED, "bold")
    label(fig, 0.786, 0.810, "인원", 11, MUTED, "bold", ha="right")
    label(fig, 0.929, 0.810, "구성비", 11, MUTED, "bold", ha="right")
    block(fig, 0.060, 0.790, 0.880, 0.0015, TRACK)
    for rank, i in enumerate(order):
        y = 0.748 - rank * 0.062
        if rank % 2 == 0:
            card(fig, 0.049, y - 0.027, 0.902, 0.054, "#F4F7FC", 0.008)
        label(fig, 0.063, y, f"{rank + 1:02d}", 11, MUTED, "bold")
        label(fig, 0.142, y, categories[i], 14 if len(categories[i]) < 7 else 12,
              INK, "bold" if rank == 0 else "normal")
        bar(fig, 0.395, y - 0.010, 0.270, 0.020, values[i], values[order[0]],
            TEAL if rank == 0 else BLUE)
        label(fig, 0.786, y, f"{values[i]}명", 14, INK, "bold", ha="right")
        card(fig, 0.827, y - 0.022, 0.112, 0.044, "#EAF3FF", 0.010)
        label(fig, 0.883, y, f"{values[i]/total:.1%}", 12, BLUE, "bold", ha="center")
    block(fig, 0.050, 0.299, 0.900, 0.037, "#1767C5")
    label(fig, 0.142, 0.317, "합계", 12, WHITE, "bold")
    label(fig, 0.786, 0.317, f"{total}명", 12, WHITE, "bold", ha="right")
    label(fig, 0.930, 0.317, "100%", 12, WHITE, "bold", ha="right")

    top_three = order[:3]
    top_share = sum(values[i] for i in top_three) / total
    label(fig, 0.046, 0.251, "핵심 포인트", 17, NAVY, "bold")
    for x, tint in ((0.042, "#EAF3FF"), (0.354, "#E9F8F2"), (0.666, "#FFF3EA")):
        card(fig, x, 0.087, 0.292, 0.137, tint, 0.016)
    label(fig, 0.060, 0.194, "명단 기준 보유회원", 10, INK, "bold")
    label(fig, 0.060, 0.143, f"{total}명", 22, BLUE, "bold")
    label(fig, 0.060, 0.105, "PDF 표제와 차이는 본문 확인", 9, MUTED)
    label(fig, 0.372, 0.194, "최다 분포 부위", 10, INK, "bold")
    label(fig, 0.372, 0.143, f"{categories[order[0]]} {values[order[0]]}명", 18, TEAL, "bold")
    label(fig, 0.372, 0.105, f"전체 회원의 {values[order[0]]/total:.1%}", 9, MUTED)
    label(fig, 0.684, 0.194, "상위 3개 부위 비중", 10, INK, "bold")
    label(fig, 0.684, 0.143, f"{top_share:.1%}", 20, ORANGE, "bold")
    label(fig, 0.684, 0.105, " · ".join(categories[i] for i in top_three), 9, MUTED)
    label(fig, 0.043, 0.046, "※ PDF 명부 기반 잠정치이며, 명부 미등재 구매자는 포함하지 않습니다.", 9, MUTED)
    fig.savefig(output, dpi=120, facecolor=BG)
    plt.close(fig)


def monthly_comparison_infographic(markdown, output):
    section = re.search(r"(?ms)^### 트레이너별 월간 운영 비교표\n.*?(?=^## |\Z)", markdown)
    if not section:
        raise ValueError("트레이너별 월간 운영 비교표를 찾지 못했습니다.")
    data = [[cell.strip().replace("**", "") for cell in line.strip("|").split("|")]
            for line in section.group().splitlines() if line.startswith("|") and not line.startswith("|---")]
    if len(data) != 8 or any(len(row) != 8 for row in data):
        raise ValueError("월간 운영 비교표에 열 8개와 트레이너 6명·합계 1행이 필요합니다.")
    rows = data[1:]
    total = rows[-1]
    for column in (1, 2, 4, 5, 6):
        if sum(int(row[column]) for row in rows[:-1] if row[column] != "—") != int(total[column]):
            raise ValueError(f"월간 운영 비교표 {data[0][column]} 합계가 다릅니다.")

    fig = base("트레이너별 월간 운영 비교", f"{period(markdown)} 기준")
    card(fig, 0.042, 0.269, 0.916, 0.510)
    centers = (0.104, 0.241, 0.358, 0.466, 0.575, 0.687, 0.806, 0.916)
    headers = ("트레이너", "전월 회원", "당월 회원", "증감", "체험 상담", "체험 등록", "재등록 표기", "전환율")
    for x, heading in zip(centers, headers):
        label(fig, x, 0.733, heading, 13, MUTED, "bold", ha="center")
    block(fig, 0.066, 0.701, 0.868, 0.002, TRACK)
    for i, row in enumerate(rows):
        y = 0.659 - i * 0.055
        is_total = i == len(rows) - 1
        card(fig, 0.059, y - 0.024, 0.882, 0.048, "#1767C5" if is_total else ("#F2F6FC" if i % 2 == 0 else WHITE), 0.008)
        for j, (x, value) in enumerate(zip(centers, row)):
            color = WHITE if is_total else (ORANGE if j == 5 else BLUE if j in (2, 7) else INK)
            label(fig, x, y, value, 16 if j == 0 else 15, color, "bold" if is_total or j in (0, 2, 5, 7) else "normal", ha="center")
    insight(fig, 0.042, "당월 보유회원", f"{total[2]}명", "PDF 명부 기준 잠정", BLUE, "#EAF3FF")
    insight(fig, 0.356, "체험 후 당월 등록", f"{total[5]}명", f"체험 상담 {total[4]}명 중", TEAL, "#E9F8F2")
    insight(fig, 0.670, "체험 전환율", total[7], "당월 체험 등록 ÷ 체험 상담", ORANGE, "#FFF3EA")
    label(fig, 0.042, 0.030, f"※ 전월 {total[1]}명은 제공된 표, 당월 {total[2]}명은 PDF 잠정치입니다. 재등록은 매출기입장 표기 행 수입니다.", 10, MUTED)
    fig.savefig(output, dpi=120, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("사용법: python charts.py statistics.md graphics/")
    source = Path(sys.argv[1]).read_text(encoding="utf-8")
    folder = Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    consultation_infographic(source, folder / "consultation_registration.png")
    trainer_infographic(source, folder / "trainer_categories.png")
    center_infographic(source, folder / "center_categories.png")
    monthly_comparison_infographic(source, folder / "trainer_monthly_comparison.png")
