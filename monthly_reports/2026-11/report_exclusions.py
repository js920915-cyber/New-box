"""Load month-specific customer exclusions from a Git-ignored private file."""

import re
from pathlib import Path


ROUTE_BLOCKED = re.compile(r"레뷰|블로거|블로그\s*체험단|체험단", re.IGNORECASE)
FOUR_DIGITS = re.compile(r"(?<!\d)\d{4}(?!\d)")


def parse_args(args, required):
    if len(args) == required:
        return args, set()
    if len(args) != required + 2 or args[-2] != "--exclude-file":
        raise ValueError("마지막에 --exclude-file private/exclusions.txt를 지정하세요.")
    source = Path(args[-1])
    if source.parent.name != "private":
        raise ValueError("제외 회원 명단은 private/ 폴더에 보관하세요.")
    excluded = {line.strip() for line in source.read_text(encoding="utf-8").splitlines()
                if line.strip() and not line.lstrip().startswith("#")}
    return args[:required], excluded


def parse_booking_args(args, required):
    """Return paths, exclusions for all metrics, and booking-only exclusions."""
    args = list(args)
    booking_excluded = set()
    if "--booking-exclude-file" in args:
        index = args.index("--booking-exclude-file")
        if index + 1 >= len(args):
            raise ValueError("--booking-exclude-file 뒤에 private/ 파일을 지정하세요.")
        source = Path(args[index + 1])
        if source.parent.name != "private":
            raise ValueError("예약 전용 제외 명단은 private/ 폴더에 보관하세요.")
        booking_excluded = {line.strip() for line in source.read_text(encoding="utf-8").splitlines()
                            if line.strip() and not line.lstrip().startswith("#")}
        del args[index:index + 2]
    paths, excluded = parse_args(args, required)
    return paths, excluded, booking_excluded


def route_exclusion_reason(rows):
    """Return why a booking is omitted from visitor-route counts, if applicable.

    Four-digit dates in clinical notes are ignored; only route fields are checked.
    """
    for row in rows:
        staff = str(row[37] or "")
        input_route = str(row[35] or "")
        if match := ROUTE_BLOCKED.search(staff + "\n" + input_route):
            return match.group(0)
        route_line = re.search(r"방문\s*경로\s*[:：]?([^\r\n]*)", staff)
        staff_route = route_line.group(1) if route_line else ""
        if FOUR_DIGITS.search(input_route) or FOUR_DIGITS.search(staff_route):
            return "네 자리 경로 코드"
    return None


def visit_route(rows):
    """Use the staff route, then a valid visitor entry when staff route is blank."""
    for row in rows:
        staff = str(row[37] or "")
        match = re.search(r"방문\s*경로\s*[:：]?([^\r\n]*)", staff)
        route = match.group(1).strip() if match else ""
        if route and not route.startswith("이름"):
            return route, "직원메모"
    for row in rows:
        route = str(row[35] or "").strip()
        if route and not ROUTE_BLOCKED.search(route) and not FOUR_DIGITS.search(route):
            return route, "예약자 입력정보8"
    return "", "미기재"


def booking_eligible(rows, excluded_names):
    """Keep a reservation only if neither person nor campaign rules exclude it."""
    return not any(row[7] in excluded_names or row[11] in excluded_names for row in rows) and not route_exclusion_reason(rows)


def consultation_bookings(reservations, excluded_names):
    """Keep the first completed booking for each exact name and phone pair.

    Reservations must be ordered by their first Excel row. The later booking is
    treated as a registration record, even when its reservation number differs.
    A missing phone never supplies evidence for merging two people.
    """
    seen = set()
    result = []
    for rows in reservations:
        if rows[0][5] != "이용완료" or not booking_eligible(rows, excluded_names):
            continue
        name, phone = str(rows[0][7] or "").strip(), str(rows[0][8] or "").strip()
        key = (name, phone) if name and phone else None
        if key is not None and key in seen:
            continue
        if key is not None:
            seen.add(key)
        result.append(rows)
    return result
