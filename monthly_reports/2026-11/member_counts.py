"""Count a local customer-list PDF without printing names or diagnoses.

The seven categories are a provisional, single-category keyword assignment.
Review ambiguous clinical descriptions before publishing a final category chart.
"""

import re
import sys
from collections import Counter

import fitz
from report_exclusions import parse_args


NAME = re.compile(r"([^\n]+?)\s*\(([MFW])/\s*\d*\s*\)")
CATEGORIES = ("척추", "어깨", "고관절/대퇴", "무릎", "발목", "기타", "퍼포먼스")


def classify(text):
    value = " ".join(text.lower().split())
    if any(word in value for word in ("performance", "p e r f o r m a n c e", "conditioning", "weight training", "physical improvement")):
        return "퍼포먼스"
    if any(word in value for word in ("shoulder", "shoudler", "rotator cuff", "rcr", "slap", "bankart", "gh joint", "clavicle")):
        return "어깨"
    if any(word in value for word in ("ankle", "atfl", "achilles", "mbo", "malleol", "trimalleol", "great toe", "mtp", "equinus")):
        return "발목"
    if any(word in value for word in ("knee", "acl", "pcl", "menisc", "menisect", "pfps", "mfx", "patella", "tibial tuberosity", "mm tear", "oats", "retinaculum", "rt.mm", "lt.mm")):
        return "무릎"
    if any(word in value for word in ("hip", "pelvic", "acetabulum", "tha", "tfl")):
        return "고관절/대퇴"
    if any(word in value for word in ("lbp", "cervical", "thoracic", "stenosis", "spinal", "disc", "경추", "척추", "추간판")):
        return "척추"
    return "기타"


def main(path, excluded=None):
    excluded = excluded or set()
    document = fitz.open(path)
    if len(document) < 6:
        raise SystemExit("회원 명단 6쪽을 찾지 못했습니다.")
    totals = Counter()
    raw_total = 0
    for number, page in enumerate(list(document)[:6], 1):
        text = page.get_text()
        marker = text.find("[재활고객 리스트]")
        if marker < 0:
            raise SystemExit(f"{number}쪽 표제를 찾지 못했습니다.")
        entries = list(NAME.finditer(text[:marker]))
        raw_total += len(entries)
        seen = set()
        counts = Counter()
        for index, match in enumerate(entries):
            end = entries[index + 1].start() if index + 1 < len(entries) else marker
            description = text[match.end():end].strip()
            key = (match.group(1).strip(), match.group(2), description)
            if key in seen:
                continue
            seen.add(key)
            if match.group(1).strip() in excluded:
                continue
            counts[classify(description)] += 1
        totals.update(counts)
        print(f"{number}쪽: 원문 {len(entries)}행, 중복·보고대상 제외 {sum(counts.values())}명", ", ".join(f"{category} {counts[category]}" for category in CATEGORIES))
    print(f"합계: 원문 {raw_total}행, 중복·보고대상 제외 {sum(totals.values())}명")
    print("카테고리:", ", ".join(f"{category} {totals[category]}" for category in CATEGORIES))


if __name__ == "__main__":
    try:
        paths, excluded = parse_args(sys.argv[1:], 1)
    except ValueError as error:
        raise SystemExit("사용법: python member_counts.py 고객명부.pdf [--exclude-file private/exclusions.txt]\n" + str(error)) from error
    main(paths[0], excluded)
