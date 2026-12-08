"""Build two repeatable 1920x1080 infographics from the monthly statistics tables."""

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
from matplotlib.patches import FancyBboxPatch, Rectangle


FONT_PATH = Path(__file__).resolve().parents[2] / "templates" / "fonts" / "NotoSansKR-VF.ttf"
if not FONT_PATH.is_file():
    raise FileNotFoundError(f"한글 폰트를 찾지 못했습니다: {FONT_PATH}")
font_manager.fontManager.addfont(str(FONT_PATH))
plt.rcParams["font.family"] = font_manager.FontProperties(fname=str(FONT_PATH)).get_name()
plt.rcParams["axes.unicode_minus"] = False

NAVY = "#172D4B"
INK = "#20334E"
MUTED = "#66788D"
BG = "#F2F5F9"
WHITE = "#FFFFFF"
BLUE = "#3768A7"
ORANGE = "#E59A36"
TEAL = "#168C86"
TRACK = "#E8EDF3"
COLORS = {
    "척추": "#4263B8",
    "어깨": "#8360B7",
    "고관절/대퇴": "#D36D70",
    "무릎": "#168C86",
    "발목": "#E29A39",
    "기타": "#788697",
    "퍼포먼스": "#62A867",
}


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
    fig.text(x, y, str(value), fontsize=size, color=color, fontweight=weight, ha=ha, va=va)


def card(fig, x, y, w, h, color=WHITE, radius=0.018, edge=None):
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
    block(fig, 0, 0.80, 1, 0.20, NAVY)
    block(fig, 0.055, 0.827, 0.008, 0.115, ORANGE)
    label(fig, 0.081, 0.921, title, 31, WHITE, "bold")
    label(fig, 0.081, 0.855, subtitle, 16, "#C9D5E4")
    return fig


def metric(fig, x, title, value, note, accent):
    card(fig, x, 0.655, 0.28, 0.114)
    block(fig, x + 0.019, 0.676, 0.005, 0.071, accent)
    label(fig, x + 0.038, 0.738, title, 14, MUTED)
    label(fig, x + 0.038, 0.700, value, 28, INK, "bold")
    label(fig, x + 0.255, 0.697, note, 12, MUTED, ha="right")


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

    fig = base("부위별 상담 및 신규 등록", f"{period(markdown)}  /  월간 보고 인포그래픽")
    metric(fig, 0.055, "상담 예약", f"{sum(consult)}건", "완료 예약", BLUE)
    metric(fig, 0.360, "신규 등록", f"{sum(registered)}명", "잠정 집계", ORANGE)
    peak = max(range(len(rows)), key=lambda i: consult[i])
    metric(fig, 0.665, "상담 최다 부위", f"{categories[peak]} {consult[peak]}건", f"신규 등록 {registered[peak]}명", TEAL)

    card(fig, 0.055, 0.115, 0.610, 0.515)
    label(fig, 0.080, 0.592, "주요 부위별 비교", 20, INK, "bold")
    block(fig, 0.341, 0.588, 0.012, 0.012, BLUE)
    label(fig, 0.360, 0.594, "상담", 13, MUTED)
    block(fig, 0.429, 0.588, 0.012, 0.012, ORANGE)
    label(fig, 0.448, 0.594, "신규 등록", 13, MUTED)
    max_value = max(consult)
    for i, (category, count, new) in enumerate(zip(categories, consult, registered)):
        y = 0.533 - i * 0.0515
        label(fig, 0.080, y - 0.005, category, 14)
        block(fig, 0.230, y + 0.006, 0.290, 0.010, TRACK)
        if count:
            block(fig, 0.230, y + 0.006, 0.290 * count / max_value, 0.010, BLUE)
        block(fig, 0.230, y - 0.014, 0.290, 0.010, TRACK)
        if new:
            block(fig, 0.230, y - 0.014, 0.290 * new / max_value, 0.010, ORANGE)
        label(fig, 0.539, y + 0.011, count, 13, BLUE, "bold")
        label(fig, 0.539, y - 0.010, new, 13, ORANGE, "bold")

    card(fig, 0.688, 0.115, 0.257, 0.515)
    label(fig, 0.714, 0.590, "한눈에 보기", 20, INK, "bold")
    label(fig, 0.714, 0.530, f"상담 최다  {categories[peak]}", 14, MUTED)
    label(fig, 0.714, 0.474, f"{consult[peak]}건", 32, TEAL, "bold")
    label(fig, 0.714, 0.420, f"전체 상담의 {consult[peak] / sum(consult):.0%}", 13, MUTED)
    block(fig, 0.714, 0.386, 0.202, 0.002, TRACK)
    peak_new = max(range(len(rows)), key=lambda i: registered[i])
    label(fig, 0.714, 0.344, f"신규 등록 최다  {categories[peak_new]}", 14, MUTED)
    label(fig, 0.714, 0.293, f"{registered[peak_new]}명", 29, ORANGE, "bold")
    unclassified = consult[categories.index("미분류")] if "미분류" in categories else 0
    label(fig, 0.714, 0.221, f"부위 미분류 상담 {unclassified}건", 13, MUTED)
    label(fig, 0.714, 0.182, "등록 분류는 잠정 집계", 12, MUTED)

    label(fig, 0.055, 0.071, f"기준  상담: 완료 예약 {sum(consult)}건의 주된 이유 1개  ·  등록: 신규 잠정 {sum(registered)}명  ·  막대는 동일 눈금", 13, MUTED)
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

    fig = base("트레이너별 보유회원 카테고리", f"{period(markdown)}  /  월간 보고 인포그래픽")
    metric(fig, 0.055, "명단 기준 보유회원", f"{sum(totals)}명", "PDF 잠정 집계", TEAL)
    metric(fig, 0.360, "담당 트레이너", f"{len(trainers)}명", "수업횟수 제외", BLUE)
    top = max(range(len(rows)), key=lambda i: totals[i])
    metric(fig, 0.665, "보유회원 최다", f"{trainers[top]} {totals[top]}명", "명단 기준", ORANGE)

    xs = [0.055, 0.360, 0.665]
    ys = [0.390, 0.140]
    for index, (trainer, counts, total) in enumerate(zip(trainers, values, totals)):
        x, y = xs[index % 3], ys[index // 3]
        card(fig, x, y, 0.280, 0.230)
        label(fig, x + 0.021, y + 0.188, trainer, 19, INK, "bold")
        label(fig, x + 0.257, y + 0.188, f"{total}명", 21, TEAL, "bold", ha="right")
        major = max(range(len(counts)), key=lambda i: counts[i])
        label(fig, x + 0.021, y + 0.148, f"가장 많은 범주  {categories[major]} {counts[major]}명", 12, MUTED)
        start = x + 0.021
        width = 0.236
        for category, count in zip(categories, counts):
            if count:
                part = width * count / total
                block(fig, start, y + 0.104, part, 0.018, COLORS[category])
                start += part
        for j, (category, count) in enumerate(zip(categories, counts)):
            xx = x + 0.022 + j * 0.0355
            block(fig, xx, y + 0.052, 0.009, 0.009, COLORS[category])
            label(fig, xx + 0.012, y + 0.057, count, 11, INK)

    # The fixed category order doubles as a compact legend for every trainer card.
    for j, category in enumerate(categories):
        x = 0.065 + j * 0.135
        block(fig, x, 0.092, 0.013, 0.013, COLORS[category])
        label(fig, x + 0.020, 0.099, category, 12, INK)
    label(fig, 0.055, 0.041, "기준  한 회원은 주된 부위·목표 1개에만 포함  ·  PDF 표제와 명단의 인원 차이는 본문 확인", 12, MUTED)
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
