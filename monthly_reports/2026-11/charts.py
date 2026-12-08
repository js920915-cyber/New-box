"""Build three repeatable 1920x1080 infographics from the monthly statistics tables."""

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


def metric(fig, x, title, value, note, accent):
    card(fig, x, 0.655, 0.28, 0.114)
    block(fig, x + 0.019, 0.676, 0.005, 0.071, accent)
    label(fig, x + 0.038, 0.738, title, 14, MUTED)
    label(fig, x + 0.038, 0.700, value, 28, INK, "bold")
    label(fig, x + 0.255, 0.697, note, 12, MUTED, ha="right")


def donut(fig, values, colors, box, total, caption):
    ax = fig.add_axes(box, zorder=5)
    ax.pie(values, colors=colors, startangle=90, counterclock=False,
           wedgeprops={"width": 0.34, "edgecolor": WHITE, "linewidth": 2})
    ax.set(aspect="equal")
    ax.axis("off")
    x, y, w, h = box
    label(fig, x + w/2, y + h/2 + 0.025, caption, 14, NAVY, "bold", ha="center")
    label(fig, x + w/2, y + h/2 - 0.035, f"{total}명" if caption == "보유회원" else f"{total}건", 31, NAVY, "bold", ha="center")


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

    fig = base("부위별 상담 및 신규 등록 현황", f"{period(markdown)} 기준")
    card(fig, 0.042, 0.271, 0.392, 0.505)
    card(fig, 0.452, 0.271, 0.506, 0.505)
    label(fig, 0.065, 0.736, "상담 부위 구성", 19, NAVY, "bold")
    palette = [COLORS.get(c, "#B9C3D1") for c in categories]
    donut(fig, consult, palette, [0.075, 0.314, 0.321, 0.377], sum(consult), "상담 완료")
    label(fig, 0.232, 0.296, f"상담 {sum(consult)}건 기준 · 주된 이유 1개", 11, MUTED, ha="center")

    label(fig, 0.477, 0.738, "부위", 13, MUTED, "bold")
    label(fig, 0.785, 0.738, "상담(건)", 13, MUTED, "bold", ha="right")
    label(fig, 0.929, 0.738, "등록(명)", 13, MUTED, "bold", ha="right")
    block(fig, 0.475, 0.709, 0.454, 0.002, TRACK)
    for i, (category, count, new) in enumerate(zip(categories, consult, registered)):
        y = 0.688 - i * 0.0475
        if i % 2 == 0:
            card(fig, 0.465, y - 0.021, 0.480, 0.043, "#F4F7FC", 0.008)
        fig.add_artist(Circle((0.486, y), 0.010, color=palette[i], transform=fig.transFigure, zorder=3))
        label(fig, 0.507, y, category, 14, INK, "bold" if count == max(consult) else "normal")
        label(fig, 0.785, y, count, 15, BLUE, "bold", ha="right")
        label(fig, 0.929, y, new, 15, ORANGE, "bold", ha="right")
    block(fig, 0.465, 0.281, 0.480, 0.045, "#1767C5")
    label(fig, 0.507, 0.303, "합계", 15, WHITE, "bold")
    label(fig, 0.785, 0.303, sum(consult), 16, WHITE, "bold", ha="right")
    label(fig, 0.929, 0.303, sum(registered), 16, WHITE, "bold", ha="right")

    peak = max(range(len(rows)), key=lambda i: consult[i])
    peak_new = max(range(len(rows)), key=lambda i: registered[i])
    insight(fig, 0.042, "상담 완료", f"{sum(consult)}건", "예약번호 기준 이용완료", BLUE, "#EAF3FF")
    insight(fig, 0.356, "상담 최다 부위", f"{categories[peak]} {consult[peak]}건", f"전체 상담의 {consult[peak]/sum(consult):.1%}", TEAL, "#E9F8F2")
    insight(fig, 0.670, "신규 등록 최다", f"{categories[peak_new]} {registered[peak_new]}명", "신규 등록은 잠정 집계", ORANGE, "#FFF3EA")
    label(fig, 0.042, 0.030, "※ 등록은 고객 명부와 매출기입장을 대조한 잠정 집계입니다.", 10, MUTED)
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
    xs = [0.042, 0.356, 0.670]
    ys = [0.473, 0.147]
    for index, (trainer, counts, total) in enumerate(zip(trainers, values, totals)):
        x, y = xs[index % 3], ys[index // 3]
        card(fig, x, y, 0.288, 0.290)
        label(fig, x + 0.020, y + 0.251, trainer, 19, INK, "bold")
        label(fig, x + 0.266, y + 0.251, f"{total}명", 21, BLUE, "bold", ha="right")
        block(fig, x + 0.018, y + 0.221, 0.250, 0.002, TRACK)
        ax = fig.add_axes([x + 0.016, y + 0.053, 0.140, 0.155], zorder=5)
        ax.pie(counts, colors=[COLORS[c] for c in categories], startangle=90,
               counterclock=False, wedgeprops={"width": 0.38, "edgecolor": WHITE, "linewidth": 1.2})
        ax.set(aspect="equal")
        ax.axis("off")
        major = max(range(len(counts)), key=lambda i: counts[i])
        label(fig, x + 0.176, y + 0.185, "최다 부위", 12, MUTED)
        label(fig, x + 0.176, y + 0.144, categories[major], 15, COLORS[categories[major]], "bold")
        label(fig, x + 0.176, y + 0.104, f"{counts[major]}명  ·  {counts[major]/total:.1%}", 14, INK, "bold")
        label(fig, x + 0.029, y + 0.026, "주된 부위·목표 1개 기준", 10, MUTED)

    card(fig, 0.042, 0.052, 0.916, 0.071, "#EBF2FC", 0.015)
    for j, category in enumerate(categories):
        x = 0.057 + j * 0.128
        fig.add_artist(Circle((x, 0.086), 0.008, color=COLORS[category], transform=fig.transFigure, zorder=3))
        label(fig, x + 0.015, 0.086, category, 12, INK)
    label(fig, 0.042, 0.025, "※ PDF 명단 기준 잠정 집계입니다. 표제와 명단의 인원 차이는 본문을 확인하세요.", 10, MUTED)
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
    fig = base("보유회원 부위별 현황", f"{period(markdown)} 기준 · PDF 명단 잠정")
    card(fig, 0.042, 0.271, 0.392, 0.505)
    card(fig, 0.452, 0.271, 0.506, 0.505)
    donut(fig, [values[i] for i in order], [COLORS[categories[i]] for i in order],
          [0.079, 0.319, 0.318, 0.382], total, "보유회원")
    label(fig, 0.238, 0.291, "1인당 주된 부위·목표 1개", 11, MUTED, ha="center")
    label(fig, 0.477, 0.738, "부위", 13, MUTED, "bold")
    label(fig, 0.785, 0.738, "인원(명)", 13, MUTED, "bold", ha="right")
    label(fig, 0.929, 0.738, "구성비", 13, MUTED, "bold", ha="right")
    block(fig, 0.475, 0.709, 0.454, 0.002, TRACK)
    for rank, i in enumerate(order):
        y = 0.678 - rank * 0.052
        if rank % 2 == 0:
            card(fig, 0.465, y - 0.021, 0.480, 0.043, "#F4F7FC", 0.008)
        fig.add_artist(Circle((0.486, y), 0.010, color=COLORS[categories[i]],
                              transform=fig.transFigure, zorder=3))
        label(fig, 0.507, y, categories[i], 14, INK, "bold" if rank == 0 else "normal")
        label(fig, 0.785, y, values[i], 15, INK, "bold", ha="right")
        label(fig, 0.929, y, f"{values[i]/total:.1%}", 15, BLUE, "bold", ha="right")
    block(fig, 0.465, 0.281, 0.480, 0.045, "#1767C5")
    label(fig, 0.507, 0.303, "합계", 15, WHITE, "bold")
    label(fig, 0.785, 0.303, total, 16, WHITE, "bold", ha="right")
    label(fig, 0.929, 0.303, "100%", 16, WHITE, "bold", ha="right")

    top_three = order[:3]
    top_share = sum(values[i] for i in top_three) / total
    insight(fig, 0.042, "명단 기준 보유회원", f"{total}명", "PDF 표제와 명단 차이는 본문 확인", BLUE, "#EAF3FF")
    insight(fig, 0.356, "최다 분포 부위", f"{categories[order[0]]} {values[order[0]]}명", f"전체 회원의 {values[order[0]]/total:.1%}", TEAL, "#E9F8F2")
    insight(fig, 0.670, "상위 3개 부위 비중", f"{top_share:.1%}", " · ".join(categories[i] for i in top_three), ORANGE, "#FFF3EA")
    label(fig, 0.042, 0.030, "※ 명부 미등재 구매자는 포함하지 않은 잠정 집계입니다.", 10, MUTED)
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
