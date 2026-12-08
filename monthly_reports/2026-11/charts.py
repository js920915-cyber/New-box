"""Render the same two 16:9 monthly charts from statistics.md tables."""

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
import numpy as np


COLORS = {
    "척추": "#4263B8",
    "어깨": "#8360B7",
    "고관절/대퇴": "#D36D70",
    "무릎": "#168C86",
    "발목": "#E29A39",
    "기타": "#788697",
    "퍼포먼스": "#62A867",
}
BG = "#F8FAFC"
INK = "#17243B"
MUTED = "#53637A"
FONT_PATH = Path(__file__).resolve().parents[2] / "templates" / "fonts" / "NotoSansKR-VF.ttf"
if not FONT_PATH.is_file():
    raise FileNotFoundError(f"한글 폰트를 찾지 못했습니다: {FONT_PATH}")
font_manager.fontManager.addfont(str(FONT_PATH))
FONT_FAMILY = font_manager.FontProperties(fname=str(FONT_PATH)).get_name()


def table(markdown, heading):
    match = re.search(rf"(?ms)^## {re.escape(heading)}(?=\s|$).*?(?=^## |\Z)", markdown)
    if not match:
        raise ValueError(f"문서에서 '{heading}' 표를 찾지 못했습니다.")
    lines = [line for line in match.group().splitlines() if line.startswith("|")]
    return [[cell.strip().replace("**", "") for cell in line.strip("|").split("|")] for line in lines if not line.startswith("|---")]


def number(value):
    return int(value.replace(",", ""))


def period(markdown):
    match = re.search(r"(?m)^# (\d{4})년 (\d{1,2})월", markdown)
    if not match:
        raise ValueError("첫 제목에 'YYYY년 M월'을 적어 주세요.")
    return f"{match.group(1)}년 {int(match.group(2))}월"


def base_figure(title, subtitle):
    plt.rcParams.update({"font.family": FONT_FAMILY, "font.size": 17, "axes.unicode_minus": False})
    fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=BG)
    fig.text(0.075, 0.915, title, fontsize=31, fontweight="bold", color=INK, ha="left")
    fig.text(0.075, 0.865, subtitle, fontsize=16, color=MUTED, ha="left")
    return fig


def consultation_chart(markdown, output):
    data = table(markdown, "5.")
    rows = [row for row in data[1:] if len(row) >= 3 and row[0] != "합계"]
    categories = [row[0] for row in rows]
    consult = np.array([number(row[1]) for row in rows])
    registered = np.array([number(row[2]) for row in rows])
    total_consult = sum(consult)
    total_registered = sum(registered)
    total_row = next((row for row in data[1:] if row[0] == "합계"), None)
    if total_row is None or (number(total_row[1]), number(total_row[2])) != (total_consult, total_registered):
        raise ValueError("부위별 상담·등록 표의 합계가 행별 숫자와 다릅니다.")
    fig = base_figure("부위별 상담 및 신규 등록", f"{period(markdown)}  |  상담 {total_consult}건  ·  신규 등록 {total_registered}명")
    ax = fig.add_axes([0.17, 0.18, 0.73, 0.61], facecolor=BG)
    y = np.arange(len(rows))[::-1]
    h = 0.34
    a = ax.barh(y + h / 2, consult, h, color="#3463A2", label="상담 예약", zorder=3)
    b = ax.barh(y - h / 2, registered, h, color="#E39A38", label="신규 등록", zorder=3)
    for bars in (a, b):
        for bar in bars:
            ax.text(bar.get_width() + 0.35, bar.get_y() + bar.get_height() / 2, f"{int(bar.get_width())}", va="center", ha="left", fontsize=15, color=INK)
    ax.set_yticks(y, categories)
    ax.set_xlim(0, max(consult) + 4)
    ax.set_xticks(range(0, max(consult) + 4, 5))
    ax.grid(axis="x", color="#DCE4EC", zorder=0)
    ax.tick_params(axis="both", length=0, colors=INK, pad=10)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.legend(handles=[a, b], labels=["상담 예약", "신규 등록"], loc="lower left", bbox_to_anchor=(0.17, 0.105), frameon=False, ncol=2, fontsize=16)
    fig.text(0.075, 0.045, "상담: 완료 예약 49건을 주된 이유 1개로 분류  |  등록: 신규 잠정 20명(전달 체험 동명이인 확인 1명 포함)", fontsize=13, color=MUTED)
    fig.savefig(output, dpi=120, facecolor=BG)
    plt.close(fig)


def trainer_chart(markdown, output):
    data = table(markdown, "9.")
    categories = data[0][1:-1]
    rows = [row for row in data[1:] if len(row) == len(data[0]) and row[0] != "합계"]
    trainers = [row[0] for row in rows]
    values = np.array([[number(x) for x in row[1:-1]] for row in rows])
    totals = values.sum(axis=1)
    if any(number(row[-1]) != total for row, total in zip(rows, totals)):
        raise ValueError("트레이너별 카테고리 합계가 담당자 행과 다릅니다.")
    total_row = next((row for row in data[1:] if row[0] == "합계"), None)
    if total_row is None or [number(value) for value in total_row[1:]] != [*values.sum(axis=0), sum(totals)]:
        raise ValueError("트레이너별 카테고리 표의 합계가 본문과 다릅니다.")
    fig = base_figure("트레이너별 보유회원 카테고리", f"{period(markdown)}  |  PDF 명단 기준 잠정 {sum(totals)}명")
    ax = fig.add_axes([0.16, 0.25, 0.76, 0.52], facecolor=BG)
    y = np.arange(len(rows))[::-1]
    left = np.zeros(len(rows))
    for index, category in enumerate(categories):
        bars = ax.barh(y, values[:, index], 0.64, left=left, color=COLORS[category], label=category, zorder=3)
        for bar, value in zip(bars, values[:, index]):
            if value >= 3:
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_y() + bar.get_height() / 2, str(value), ha="center", va="center", color="white", fontweight="bold", fontsize=14)
        left += values[:, index]
    for yy, value in zip(y, totals):
        ax.text(value + 0.35, yy, f"{value}명", ha="left", va="center", fontsize=16, fontweight="bold", color=INK)
    ax.set_yticks(y, trainers)
    ax.set_xlim(0, max(totals) + 4)
    ax.set_xticks(range(0, max(totals) + 4, 5))
    ax.grid(axis="x", color="#DCE4EC", zorder=0)
    ax.tick_params(axis="both", length=0, colors=INK, pad=10)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.legend(loc="lower center", bbox_to_anchor=(0.5, 0.14), frameon=False, ncol=7, fontsize=13, columnspacing=1.0, handlelength=1.2)
    fig.text(0.075, 0.045, "한 회원은 주된 부위·목표 1개에만 포함  |  PDF 표제 인원 127명과 명단 중복 제외 122명은 차이가 있음", fontsize=13, color=MUTED)
    fig.savefig(output, dpi=120, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("사용법: python charts.py statistics.md graphics/")
    source = Path(sys.argv[1]).read_text(encoding="utf-8")
    folder = Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    consultation_chart(source, folder / "consultation_registration.png")
    trainer_chart(source, folder / "trainer_categories.png")
