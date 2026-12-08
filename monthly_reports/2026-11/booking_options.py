"""Count completed booking options once per reservation ID, without client details."""

import sys
from collections import Counter

from openpyxl import load_workbook
from report_exclusions import parse_args


def main(path, excluded=None):
    excluded = excluded or set()
    sheet = load_workbook(path, read_only=True, data_only=True).active
    reservations = {}
    for row in list(sheet.values)[3:]:
        reservations.setdefault(row[0], []).append(row)
    complete = [rows for rows in reservations.values()
                if rows[0][5] == "이용완료" and not any(row[7] in excluded or row[11] in excluded for row in rows)]
    counts = Counter()
    for rows in complete:
        options = {row[17] for row in rows if row[17]}
        if not options:
            counts["옵션 미표기"] += 1
        if "1:1 재활 체험/상담" in options:
            counts["체험/상담 포함"] += 1
        if "방문상담" in options:
            counts["방문상담 포함"] += 1
        if "달리기 분석" in options:
            counts["달리기 분석 포함"] += 1
        if len(options) > 1:
            counts["복수 옵션"] += 1
    cancelled = sum(rows[0][5] != "이용완료" for rows in reservations.values())
    print("보고 대상 이용완료 예약:", len(complete), "원본 취소 예약:", cancelled)
    for key, value in counts.items():
        print(key, value)


if __name__ == "__main__":
    try:
        paths, excluded = parse_args(sys.argv[1:], 1)
    except ValueError as error:
        raise SystemExit("사용법: python booking_options.py 예약자관리.xlsx [--exclude-file private/exclusions.txt]\n" + str(error)) from error
    main(paths[0], excluded)
