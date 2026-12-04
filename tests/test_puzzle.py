import pytest

from core.puzzle import conflicts, parse, solve, validate


def test_parse_accepts_81_character_line(known_puzzle):
    assert parse(known_puzzle) == known_puzzle


def test_parse_accepts_nine_lines(known_puzzle):
    text = "\n".join(known_puzzle[i : i + 9] for i in range(0, 81, 9))

    assert parse(text) == known_puzzle


def test_parse_accepts_grid_separators(known_puzzle):
    rows = [
        "|".join(known_puzzle[i + j : i + j + 3] for j in (0, 3, 6))
        for i in range(0, 81, 9)
    ]
    text = "\n".join(
        row if index % 3 != 2 or index == 8 else f"{row}\n---+---+---"
        for index, row in enumerate(rows)
    )

    assert parse(text) == known_puzzle


def test_parse_accepts_equals_as_a_grid_separator(known_puzzle):
    text = "=".join(known_puzzle[i : i + 9] for i in range(0, 81, 9))

    assert parse(text) == known_puzzle


def test_parse_converts_all_blank_characters_to_zero(known_puzzle):
    text = "0._-*" + known_puzzle[5:]

    assert parse(text) == "00000" + known_puzzle[5:]


def test_parse_reports_wrong_length():
    with pytest.raises(ValueError, match=r"^Found 3 cells, expected 81\.$"):
        parse("123")


def test_parse_reports_unexpected_characters(known_puzzle):
    text = known_puzzle[:10] + "x" + known_puzzle[11:]

    with pytest.raises(ValueError, match=r"^Unexpected characters: x$"):
        parse(text)


def test_conflicts_reports_duplicate_digit_in_row(known_puzzle):
    duplicate = known_puzzle[:2] + "5" + known_puzzle[3:]

    assert {
        "msg": "Two 5s in Row 1.",
        "cells": [0, 2],
    } in conflicts(duplicate)


def test_validate_reports_a_puzzle_with_no_solution(known_puzzle):
    unsolvable = known_puzzle[:2] + "1" + known_puzzle[3:]

    assert not conflicts(unsolvable)
    assert validate(unsolvable) == [
        {"msg": "This puzzle has no solution. Check for a typo.", "cells": []}
    ]


def test_validate_reports_multiple_solutions():
    assert validate("0" * 81) == [
        {
            "msg": "Fewer than 17 clues: a puzzle cannot have a unique solution.",
            "cells": [],
        },
        {"msg": "This puzzle has multiple solutions. Check for a typo.", "cells": []},
    ]


def test_solve_returns_the_unique_solution_for_known_puzzle(known_puzzle):
    expected_solution = (
        "534678912672195348198342567859761423426853791713924856961537284287419635"
        "345286179"
    )

    assert solve(known_puzzle, limit=2) == [expected_solution]
