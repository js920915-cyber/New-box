"""Local-only checks for monthly sales and booking exports; prints no customer names."""

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from openpyxl import load_workbook
from report_exclusions import booking_eligible, consultation_bookings, parse_booking_args, route_exclusion_reason, visit_route


def rows(path):
    return list(load_workbook(path, read_only=True, data_only=True).active.values)


def amount(value):
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else 0


def names(value):
    normalized = re.sub(r"\[H\]|\(H\)", "", str(value or "")).strip()
    return normalized.split("&") if "&" in normalized else [normalized]


def sales(pos_path, bro_path, excluded=None):
    excluded = excluded or set()
    pos, bro = rows(pos_path), rows(bro_path)
    pos_totals, bro_totals = defaultdict(float), defaultdict(float)
    pos_refs, bro_refs = defaultdict(list), defaultdict(list)
    for line, row in enumerate(pos[1:], 2):
        value = amount(row[5])
        for name in names(row[4]):
            pos_totals[name] += value / len(names(row[4]))
            pos_refs[name].append(line)
    for line, row in enumerate(bro[4:117], 5):
        if not isinstance(row[6], (int, float)):
            continue
        name = names(row[2])[0]
        bro_totals[name] += row[6]
        bro_refs[name].append(line)
    keys = set(pos_totals) | set(bro_totals)
    print("상품결제단위 순액:", f"{sum(pos_totals.values()):,.0f}")
    print("브로제이 가격 합계:", f"{sum(bro_totals.values()):,.0f}")
    print("차액:", f"{sum(pos_totals.values()) - sum(bro_totals.values()):,.0f}")
    print("고객별 일치:", sum(pos_totals[k] == bro_totals[k] for k in keys), "/", len(keys))
    if excluded:
        report_keys = keys - excluded
        report_pos = sum(pos_totals[k] for k in report_keys)
        report_bro = sum(bro_totals[k] for k in report_keys)
        print("보고용 상품결제단위 순액:", f"{report_pos:,.0f}")
        print("보고용 브로제이 가격 합계:", f"{report_bro:,.0f}")
        print("보고용 차액:", f"{report_pos - report_bro:,.0f}")
        print("보고용 고객별 일치:", sum(pos_totals[k] == bro_totals[k] for k in report_keys), "/", len(report_keys))
    print("불일치: 순번, 상품결제단위 행, 브로제이 행, 차액")
    for index, name in enumerate(sorted(k for k in keys if pos_totals[k] != bro_totals[k]), 1):
        print(index, ",".join(map(str, pos_refs[name])) or "-", ",".join(map(str, bro_refs[name])) or "-", f"{pos_totals[name] - bro_totals[name]:,.0f}")
    products = Counter(row[5] for row in bro[4:117] if isinstance(row[6], (int, float)))
    print("브로제이 원본 상품 건수:")
    for product, count in products.items():
        print(product or "상품명 미기재", count)
    if excluded:
        report_products = Counter(row[5] for row in bro[4:117]
                                  if isinstance(row[6], (int, float)) and names(row[2])[0] not in excluded)
        print("브로제이 보고용 상품 건수:")
        for product, count in report_products.items():
            print(product or "상품명 미기재", count)


def bookings(path, excluded=None):
    excluded = excluded or set()
    unique = {}
    for line, row in enumerate(rows(path)[3:], 4):
        unique.setdefault(row[0], []).append((line, row))
    eligible = consultation_bookings(([row for line, row in items] for items in unique.values()), excluded)
    first_lines = {id(items[0][1]): items[0][0] for items in unique.values()}
    complete = [(first_lines[id(rows[0])], rows[0]) for rows in eligible]
    missing = []
    channels = Counter()
    route_sources = Counter()
    for line, row in complete:
        route, source = visit_route([item for _, item in unique[row[0]]])
        route_sources[source] += 1
        if not route:
            missing.append(line)
        elif "블로그" in route or "인스타" in route:
            channels["블로그/인스타"] += 1
        elif "지인" in route or "남편" in route:
            channels["지인소개"] += 1
        elif any(word in route for word in ("배너", "지나가", "같은 건물")):
            channels["간판/배너/광고판"] += 1
        elif any(word in route for word in ("인터넷", "검색", "네이버")):
            channels["인터넷"] += 1
        else:
            channels["기타/검토"] += 1
    cancelled = sum(items[0][1][5] != "이용완료" for items in unique.values())
    campaign_excluded = sum(items[0][1][5] == "이용완료"
                            and not any(row[7] in excluded or row[11] in excluded for line, row in items)
                            and route_exclusion_reason([row for line, row in items]) is not None
                            for items in unique.values())
    eligible_count = sum(items[0][1][5] == "이용완료" and booking_eligible([row for line, row in items], excluded)
                         for items in unique.values())
    print("보고 대상 완료 예약:", eligible_count, "중복 정리 후 상담:", len(complete), "원본 취소 예약:", cancelled)
    print("금지 문구·네 자리 경로 코드 제외 예약:", campaign_excluded)
    print("방문경로(직원메모 우선, 입력정보8 보완):", dict(channels), "미기재:", len(missing), "입력정보8 보완:", route_sources["예약자 입력정보8"])
    print("미기재 Excel 행:", ",".join(map(str, missing)))


if __name__ == "__main__":
    try:
        paths, excluded, booking_excluded = parse_booking_args(sys.argv[1:], 3)
    except ValueError as error:
        raise SystemExit("사용법: python reconcile.py 상품결제단위.xlsx 브로제이.xlsx 예약자관리.xlsx [--exclude-file private/exclusions.txt] [--booking-exclude-file private/booking_exclusions.txt]\n" + str(error)) from error
    for path in paths:
        if not Path(path).is_file():
            raise SystemExit(f"파일 없음: {path}")
    sales(paths[0], paths[1], excluded)
    bookings(paths[2], excluded | booking_excluded)
