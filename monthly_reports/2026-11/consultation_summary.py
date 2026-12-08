"""Report consultation types using the sales ledger as the primary source."""

import sys

from openpyxl import load_workbook
from report_exclusions import consultation_bookings, parse_booking_args


def main(sales_path, booking_path, excluded=None, booking_excluded=None):
    excluded = excluded or set()
    booking_excluded = booking_excluded or set()
    sales = list(load_workbook(sales_path, read_only=True, data_only=True).active.values)[4:117]
    booked = list(load_workbook(booking_path, read_only=True, data_only=True).active.values)[3:]
    reservations = {}
    for row in booked:
        reservations.setdefault(row[0], []).append(row)
    completed = len(consultation_bookings(reservations.values(), excluded | booking_excluded))
    trial = sum(row[5] == "평가&체험" and row[2] not in excluded and isinstance(row[6], (int, float)) for row in sales)
    running = sum(row[5] == "3D 달리기분석" and row[2] not in excluded and isinstance(row[6], (int, float)) for row in sales)
    general = completed - trial - running
    if general < 0:
        raise SystemExit("매출 상담 건수가 완료 예약 건수를 넘습니다. 총계 기준을 확인하세요.")
    print(f"중복 정리 후 상담 {completed}건 = 체험평가 {trial}건 + 달리기분석 {running}건 + 일반(방문)상담 {general}건")
    print("체험평가·달리기분석은 매출기입장 결제 행, 일반상담은 중복 정리 후 상담에서 차감한 잔여 건수입니다.")


if __name__ == "__main__":
    try:
        paths, excluded, booking_excluded = parse_booking_args(sys.argv[1:], 2)
    except ValueError as error:
        raise SystemExit("사용법: python consultation_summary.py 당월매출.xlsx 예약자관리.xlsx [--exclude-file private/exclusions.txt] [--booking-exclude-file private/booking_exclusions.txt]\n" + str(error)) from error
    main(*paths, excluded, booking_excluded)
