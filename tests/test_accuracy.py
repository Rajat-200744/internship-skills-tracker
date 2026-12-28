import pytest

from accuracy import score


def test_perfect():
    assert score([({"SQL"}, {"SQL"})]) == {"precision": 1.0, "recall": 1.0, "f1": 1.0}


def test_mixed_adds_up_all_postings():
    s = score([({"SQL", "Python"}, {"SQL", "Excel"}), ({"R"}, {"R"}), ({"dbt"}, set())])
    assert s["precision"] == pytest.approx(2 / 3)
    assert s["recall"] == pytest.approx(2 / 4)
    assert s["f1"] == pytest.approx(4 / 7)


def test_no_division_by_zero():
    assert score([(set(), set())]) == {"precision": 0.0, "recall": 0.0, "f1": 0.0}
