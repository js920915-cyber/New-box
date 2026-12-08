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

    lines = ["# 체험평가·수강권 결제 개인별 대조 (비공개)", "", "같은 달에 두 결제가 있으면 날짜 순서와 관계없이 연결한다. 이름이 같은 다른 사람인지 확인이 필요한 경우는 별도 검수한다.", "",
             "## 10월 체험자", "", "| 이름 | 10월 체험 | 10월 수강권 | 11월 수강권 | 판정 |", "|---|---|---|---|---|"]
    for name in sorted(pt):
        if name in pp:
            status = "10월 체험평가·수강권 결제 모두 있음"
        elif name in cp:
            status = "11월 첫 구매 후보 (동명이인 확인)" if name not in ct else "11월 체험·수강권 구매와 연결, 분류 확인"
        else:
            status = "11월 말까지 수강권 구매 미확인"
        lines.append(f"| {name} | {refs(prior[name]['trial'])} | {refs(prior[name]['pass'])} | {refs(current[name]['pass'])} | {status} |")
    lines += ["", "## 11월 체험자", "", "| 이름 | 11월 체험 | 11월 수강권 | 10월 수강권 | 판정 |", "|---|---|---|---|---|"]
    for name in sorted(ct):
        if name in cp:
            status = "기존 회원의 체험·재구매" if name in pp else "11월 체험평가·첫 수강권 구매 후보"
        else:
            status = "11월 말까지 수강권 구매 미확인"
        lines.append(f"| {name} | {refs(current[name]['trial'])} | {refs(current[name]['pass'])} | {refs(prior[name]['pass'])} | {status} |")
    for month, entries in (("10월", prior), ("11월", current)):
        lines += ["", f"## {month} 체험·수강권 같은 날 결제", "", "| 이름 | 결제일 | 체험 Excel 행 | 수강권 Excel 행 | 담당 트레이너 | 구분 |", "|---|---|---|---|---|---|"]
        for name in sorted(entries):
            trials, passes = entries[name]["trial"], entries[name]["pass"]
            same_days = {trial["date"] for trial in trials} & {p["date"] for p in passes}
            for day in sorted(same_days):
                trial_rows = ", ".join(str(t["row"]) for t in trials if t["date"] == day)
                pass_rows = ", ".join(str(p["row"]) for p in passes if p["date"] == day)
                trainer = next(p["trainer"] for p in passes if p["date"] == day)
                status = "10월 수강권 구매 이력 있음" if month == "11월" and name in pp else "같은 날짜 결제; 집계에 영향 없음"
                lines.append(f"| {name} | {day.isoformat()} | {trial_rows} | {pass_rows} | {trainer} | {status} |")
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(prior_path, current_path, prior_sheet=None, current_sheet=None, private_path=None, exclusions_path=None):
    prior = sales(prior_path, prior_sheet)
    current = sales(current_path, current_sheet)
    if exclusions_path:
        source = Path(exclusions_path)
        if source.parent.name != "private":
            raise ValueError("제외 회원 명단은 private/ 폴더 안에만 두세요.")
        excluded = {normalized(line) for line in source.read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("#")}
        for name in excluded:
            current.pop(name, None)
    pt = {name for name, rows in prior.items() if rows["trial"]}
    pp = {name for name, rows in prior.items() if rows["pass"]}
    ct = {name for name, rows in current.items() if rows["trial"]}
    cp = {name for name, rows in current.items() if rows["pass"]}

    current_trial_pass = ct & cp
    current_first = current_trial_pass - pp
    current_repeat = current_trial_pass & pp
    prior_first_current = (pt & cp) - pp - ct
    prior_trial_prior_pass = pt & pp

    # Within the same month, payment order is irrelevant to the trial-to-pass match.
    by_trainer = Counter(row["trainer"] for rows in current.values() for row in rows["trial"])
    first_by_trainer = Counter(current[name]["pass"][0]["trainer"] for name in current_first)
    repeat_by_trainer = Counter(current[name]["pass"][0]["trainer"] for name in current_repeat)
    prior_by_trainer = Counter(current[name]["pass"][0]["trainer"] for name in prior_first_current)

    print("전월 체험 인원:", len(pt))
    print("  전월 체험평가·수강권 결제 모두 있음:", len(prior_trial_prior_pass))
    print("  당월 첫 수강권 구매 후보:", len(prior_first_current))
    print("  당월 말까지 수강권 구매 확인 안 됨:", len(pt - pp - cp))
    print("당월 체험 인원:", len(ct))
    print("  당월 체험평가·수강권 결제 모두 있음:", len(current_trial_pass))
    print("  이 중 전월 수강권 구매 이력 있음:", len(current_repeat))
    print("  전월 수강권 이력 없는 당월 구매:", len(current_first))
    print("  당월 수강권 구매 확인 안 됨:", len(ct - cp))
    print("당월 수강권 구매자:", len(cp), "결제 행:", sum(len(current[name]["pass"]) for name in cp))
    print("당월 신규 후보 합계:", len(current_first | prior_first_current))
    print("담당자 | 당월 체험 | 당월 체험자의 첫 구매 | 당월 체험자의 기존회원 구매 | 전월 체험 후 첫 구매 후보")
    for trainer in sorted(by_trainer):
        print(trainer, by_trainer[trainer], first_by_trainer[trainer], repeat_by_trainer[trainer], prior_by_trainer[trainer])
    print("주의: 이름 일치만으로 연결한 잠정 집계입니다. 동명이인과 전월 이전 구매 이력은 별도 확인하세요.")
    if private_path:
        write_private_report(prior, current, private_path)


if __name__ == "__main__":
    args = sys.argv[1:]
    private_path = None
    exclusions_path = None
    if "--private-report" in args:
        index = args.index("--private-report")
        if index + 1 >= len(args):
            raise SystemExit("--private-report 뒤에 private/ 폴더의 파일 경로를 적으세요.")
        private_path = args[index + 1]
        del args[index:index + 2]
    if "--exclude-file" in args:
        index = args.index("--exclude-file")
        if index + 1 >= len(args):
            raise SystemExit("--exclude-file 뒤에 private/ 폴더의 파일 경로를 적으세요.")
        exclusions_path = args[index + 1]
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
        main(args[0], args[0], dated[0][2], dated[1][2], private_path, exclusions_path)
    elif len(args) == 2:
        main(args[0], args[1], private_path=private_path, exclusions_path=exclusions_path)
    else:
        raise SystemExit("사용법: python conversion.py 전월매출.xlsx 당월매출.xlsx 또는 python conversion.py 전월당월.xlsx [--exclude-file private/제외.txt] [--private-report private/대조.md]")
