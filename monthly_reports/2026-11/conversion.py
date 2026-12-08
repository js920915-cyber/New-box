"""Compare prior-month trials with current-month pass buyers without printing names."""

import re
import sys
from collections import Counter, defaultdict

from openpyxl import load_workbook


def normalized(value):
    return re.sub(r"\s|\[H\]|\(H\)", "", str(value or ""))


def sales(path):
    sheet = load_workbook(path, read_only=True, data_only=True).active
    return [row for row in list(sheet.values)[4:117] if isinstance(row[6], (int, float))]


def main(prior_path, current_path):
    prior, current = sales(prior_path), sales(current_path)
    prior_trials = {normalized(row[2]) for row in prior if row[5] == "평가&체험"}
    prior_passes = {normalized(row[2]) for row in prior if "회권" in str(row[5])}
    current_trials = {normalized(row[2]) for row in current if row[5] == "평가&체험"}
    passes = defaultdict(list)
    for row in current:
        if "회권" in str(row[5]):
            passes[normalized(row[2])].append(row)
    current_new = current_trials & passes.keys()
    prior_new = (prior_trials & passes.keys()) - prior_passes - current_trials
    repeat = passes.keys() - current_new - prior_new
    by_trainer = Counter(row[3] for row in current if row[5] == "평가&체험")
    new_by_trainer = Counter(passes[name][0][3] for name in current_new | prior_new)
    same_month_by_trainer = Counter(passes[name][0][3] for name in current_new)
    print("전월 체험 결제 인원:", len(prior_trials))
    print("당월 체험 결제 인원:", len(current_trials))
    print("당월 수강권 구매자:", len(passes), "수강권 결제 행:", sum(map(len, passes.values())))
    print("당월 체험 후 구매:", len(current_new), "전월 체험 후 첫 구매 후보:", len(prior_new), "재등록 추정:", len(repeat))
    print("전월 체험자 중 전월 수강권도 구매한 당월 구매자:", len((prior_trials & passes.keys()) & prior_passes))
    print("담당자, 당월 체험 결제, 당월 체험 후 구매, 전월 체험 후 첫 구매 포함 신규")
    for trainer in sorted(by_trainer):
        print(trainer, by_trainer[trainer], same_month_by_trainer[trainer], new_by_trainer[trainer])
    print("주의: 동일 이름만으로 연결합니다. 동명이인과 담당자 변경은 원본에서 확인하세요.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("사용법: python conversion.py 전월매출.xlsx 당월매출.xlsx")
    main(sys.argv[1], sys.argv[2])
