"""Report consultation types using the sales ledger as the primary source."""

import sys

from openpyxl import load_workbook


def main(sales_path, booking_path):
    sales = list(load_workbook(sales_path, read_only=True, data_only=True).active.values)[4:117]
    booked = list(load_workbook(booking_path, read_only=True, data_only=True).active.values)[3:]
    reservations = {}
    for row in booked:
        reservations.setdefault(row[0], row)
    completed = sum(row[5] == "이용완료" for row in reservations.values())
    trial = sum(row[5] == "평가&체험" and isinstance(row[6], (int, float)) for row in sales)
    running = sum(row[5] == "3D 달리기분석" and isinstance(row[6], (int, float)) for row in sales)
    general = completed - trial - running
    if general < 0:
        raise SystemExit("매출 상담 건수가 완료 예약 건수를 넘습니다. 총계 기준을 확인하세요.")
    print(f"완료 예약 {completed}건 = 체험평가 {trial}건 + 달리기분석 {running}건 + 일반(방문)상담 {general}건")
    print("체험평가·달리기분석은 매출기입장 결제 행, 일반상담은 완료 예약에서 차감한 잔여 건수입니다.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("사용법: python consultation_summary.py 당월매출.xlsx 예약자관리.xlsx")
    main(sys.argv[1], sys.argv[2])
