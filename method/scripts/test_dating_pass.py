"""Tests of the placing logic of dating_pass.py (the rule: method/dating-pass-rule.md).

Run:  python -I method/scripts/test_dating_pass.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dating_pass as DP  # noqa: E402

CASES = []


def case(f):
    CASES.append(f)
    return f


@case
def place_inside_first_half_is_early():
    assert DP.place(24, 29, anchored=True) == "early"
    assert DP.place(26, 26, anchored=True) == "early"


@case
def place_inside_second_half_is_late():
    assert DP.place(30, 35, anchored=True) == "late"
    assert DP.place(32, 32, anchored=True) == "late"


@case
def place_across_the_cut_with_an_anchor_is_on_the_cut():
    assert DP.place(29, 30, anchored=True) == "on the cut"
    assert DP.place(24, 32, anchored=True) == "on the cut"


@case
def place_with_the_reign_only_is_no_anchor():
    assert DP.place(24, 35, anchored=False) == "no anchor"


@case
def intersect_takes_the_overlap():
    assert DP.intersect([(24, 35), (25, 30), (29, 32)]) == (29, 30)


@case
def intersect_of_disjoint_ranges_is_none():
    assert DP.intersect([(24, 27), (30, 35)]) is None


@case
def chance_early_counts_years_of_the_range_in_the_first_half():
    assert DP.chance_early(24, 35) == 0.5
    assert DP.chance_early(29, 30) == 0.5
    assert DP.chance_early(24, 32) == 6 / 9.0
    assert DP.chance_early(30, 35) == 0.0
    assert DP.chance_early(25, 28) == 1.0


@case
def parse_range_reads_one_year_or_two():
    assert DP.parse_range("32") == (32, 32)
    assert DP.parse_range("25-30") == (25, 30)
    assert DP.parse_range("25–30") == (25, 30)


@case
def decision_row_checks_its_own_placement():
    row = {"event_id": "X", "year_from": "29", "year_to": "30", "placement": "on the cut", "anchors": "A2|K40|...", "reason": "r"}
    assert DP.check_decision(row) == []
    row["placement"] = "late"
    assert DP.check_decision(row) != []
    row = {"event_id": "X", "year_from": "", "year_to": "", "placement": "conflict", "anchors": "A1|a|b; A3|c|d", "reason": "r"}
    assert DP.check_decision(row) == []
    row = {"event_id": "X", "year_from": "24", "year_to": "35", "placement": "no anchor", "anchors": "", "reason": "r"}
    assert DP.check_decision(row) == []
    row["anchors"] = "A3|K44|..."
    assert DP.check_decision(row) != []


def main():
    failed = 0
    for f in CASES:
        try:
            f()
            print("ok   " + f.__name__)
        except Exception as e:  # noqa: BLE001
            failed += 1
            print("FAIL " + f.__name__ + ": " + repr(e))
    print("cases %d | failed %d" % (len(CASES), failed))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
