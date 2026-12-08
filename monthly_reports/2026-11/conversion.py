"""Trace trial buyers into class-pass purchases across the prior and current months.

Print aggregates only. Name-level matches and same-name ambiguity require a private review.
"""

import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

from openpyxl import load_workbook


def normalized(value):
    return re.sub(r"\s|\[H\]|\(H\)", "", str(value or ""))


def payment_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    cleaned = re.sub(r"\.+", ".", str(value or "").strip())
    match = re.fullmatch(r"(\d{2,4})\.(\d{1,3})\.(\d{1,2})\.?", cleaned)
    if not match:
        raise ValueError(f"날짜를 읽을 수 없습니다: {value!r}")
    year, month, day = map(int, match.groups())
    return date(year + 2000 if year < 100 else year, month, day)


def sales(path, sheet_name=None):
    workbook = load_workbook(path, read_only=True, data_only=True)
    sheet = workbook[sheet_name] if sheet_name else workbook.active
    entries = defaultdict(lambda: {"trial": [], "pass": []})
    for excel_row, row in enumerate(sheet.iter_rows(min_row=5, values_only=True), 5):
        if not isinstance(row[6], (int, float)) or not row[2]:
            continue
        product = str(row[5] or "")
        kind = "trial" if product == "평가&체험" else "pass" if "회권" in product else None
        if kind:
            entries[normalized(row[2])][kind].append(
                {"row": excel_row, "date": payment_date(row[1]), "trainer": str(row[3] or "").removesuffix("T")}
            )
    return entries


def has_after_trial(entries, name):
    trials, passes = entries[name]["trial"], entries[name]["pass"]
    return bool(trials and passes and min(p["date"] for p in passes) >= min(t["date"] for t in trials))


def write_private_report(prior, current, path):
    target = Path(path)
    if target.parent.name != "private":
        raise ValueError("이름별 대조표는 private/ 폴더 안에만 저장하세요.")
    target.parent.mkdir(parents=True, exist_ok=True)
    pt = {name for name, rows in prior.items() if rows["trial"]}
    pp = {name for name, rows in prior.items() if rows["pass"]}
    ct = {name for name, rows in current.items() if rows["trial"]}
    cp = {name for name, rows in current.items() if rows["pass"]}

    def refs(rows):
        return ", ".join(f"{row['row']}행({row['date'].isoformat()})" for row in rows) or "—"

    lines = ["# 체험 후 수강권 등록 개인별 대조 (비공개)", "", "이름 일치 기준의 잠정 연결이다. 당일 결제의 실제 진행 순서와 동명이인은 원본으로 확인한다.", "",
             "## 10월 체험자", "", "| 이름 | 10월 체험 | 10월 수강권 | 11월 수강권 | 판정 |", "|---|---|---|---|---|"]
    for name in sorted(pt):
        if name in pp and has_after_trial(prior, name):
            status = "10월 체험 당일/이후 수강권 구매"
        elif name in pp:
            status = "체험 이전 수강권 구매"
        elif name in cp:
            status = "11월 첫 구매 후보 (동명이인 확인)" if name not in ct else "11월 체험·수강권 구매와 연결, 분류 확인"
        else:
            status = "11월 말까지 수강권 구매 미확인"
        lines.append(f"| {name} | {refs(prior[name]['trial'])} | {refs(prior[name]['pass'])} | {refs(current[name]['pass'])} | {status} |")
    lines += ["", "## 11월 체험자", "", "| 이름 | 11월 체험 | 11월 수강권 | 10월 수강권 | 판정 |", "|---|---|---|---|---|"]
    for name in sorted(ct):
        if name in cp and has_after_trial(current, name):
            status = "기존 회원의 체험·재구매" if name in pp else "11월 체험 당일/이후 첫 구매 후보"
        elif name in cp:
            status = "체험 이전 수강권 구매"
        else:
            status = "11월 말까지 수강권 구매 미확인"
        lines.append(f"| {name} | {refs(current[name]['trial'])} | {refs(current[name]['pass'])} | {refs(prior[name]['pass'])} | {status} |")
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(prior_path, current_path, prior_sheet=None, current_sheet=None, private_path=None):
    prior = sales(prior_path, prior_sheet)
    current = sales(current_path, current_sheet)
    pt = {name for name, rows in prior.items() if rows["trial"]}
    pp = {name for name, rows in prior.items() if rows["pass"]}
    ct = {name for name, rows in current.items() if rows["trial"]}
    cp = {name for name, rows in current.items() if rows["pass"]}

    current_trial_pass = {name for name in ct & cp if has_after_trial(current, name)}
    current_first = current_trial_pass - pp
    current_repeat = current_trial_pass & pp
    prior_first_current = (pt & cp) - pp - ct
    prior_trial_prior_pass = {name for name in pt & pp if has_after_trial(prior, name)}
    prior_pass_before_trial = (pt & pp) - prior_trial_prior_pass

    # A pass on the same date as a trial counts; within-day order is unavailable.
    by_trainer = Counter(row["trainer"] for rows in current.values() for row in rows["trial"])
    first_by_trainer = Counter(current[name]["pass"][0]["trainer"] for name in current_first)
    repeat_by_trainer = Counter(current[name]["pass"][0]["trainer"] for name in current_repeat)
    prior_by_trainer = Counter(current[name]["pass"][0]["trainer"] for name in prior_first_current)

    print("전월 체험 인원:", len(pt))
    print("  전월 체험 당일/이후 전월 수강권 구매:", len(prior_trial_prior_pass))
    print("  전월 수강권이 체험보다 먼저 결제됨:", len(prior_pass_before_trial))
    print("  당월 첫 수강권 구매 후보:", len(prior_first_current))
    print("  당월 말까지 수강권 구매 확인 안 됨:", len(pt - pp - cp))
    print("당월 체험 인원:", len(ct))
    print("  당월 체험 당일/이후 수강권 구매:", len(current_trial_pass))
    print("  이 중 전월 수강권 구매 이력 있음:", len(current_repeat))
    print("  전월 수강권 이력 없는 당월 구매:", len(current_first))
    print("  당월 수강권 구매 확인 안 됨:", len(ct - cp))
    print("당월 수강권 구매자:", len(cp), "결제 행:", sum(len(current[name]["pass"]) for name in cp))
    print("당월 신규 후보 합계:", len(current_first | prior_first_current))
    print("담당자 | 당월 체험 | 당월 체험 후 첫 구매 | 당월 체험 후 기존회원 구매 | 전월 체험 후 첫 구매 후보")
    for trainer in sorted(by_trainer):
        print(trainer, by_trainer[trainer], first_by_trainer[trainer], repeat_by_trainer[trainer], prior_by_trainer[trainer])
    print("주의: 이름 일치만으로 연결한 잠정 집계입니다. 동명이인·당일 결제 순서·전월 이전 구매는 별도 확인하세요.")
    if private_path:
        write_private_report(prior, current, private_path)


if __name__ == "__main__":
    args = sys.argv[1:]
    private_path = None
    if "--private-report" in args:
        index = args.index("--private-report")
        if index + 1 >= len(args):
            raise SystemExit("--private-report 뒤에 private/ 폴더의 파일 경로를 적으세요.")
        private_path = args[index + 1]
        del args[index:index + 2]
    if len(args) == 1:
        workbook = load_workbook(args[0], read_only=True, data_only=True)
        dated = []
        for sheet in workbook:
            match = re.search(r"(\d{2,4})\.(\d{1,2})월", sheet.title)
            if match:
                dated.append((int(match.group(1)), int(match.group(2)), sheet.title))
        if len(dated) != 2:
            raise SystemExit("한 파일 방식은 전월·당월 시트 제목에 '26.10월'처럼 연월이 필요합니다.")
        dated.sort()
        main(args[0], args[0], dated[0][2], dated[1][2], private_path)
    elif len(args) == 2:
        main(args[0], args[1], private_path=private_path)
    else:
        raise SystemExit("사용법: python conversion.py 전월매출.xlsx 당월매출.xlsx 또는 python conversion.py 전월당월.xlsx [--private-report private/대조.md]")
