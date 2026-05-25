"""Tests projection effectifs."""
import pandas as pd

from src.models.projection import (
    departures_by_year,
    project_from_dataframe,
    recruitment_to_stabilize,
)


def test_departures_by_year():
    df = pd.DataFrame({"age": [59, 62, 45]})
    deps = departures_by_year(df, retirement_age=60, years=3)
    assert deps[0] == 1
    assert sum(deps) >= 1


def test_project_shrinks_without_recruitment():
    df = pd.DataFrame({"age": [58, 59, 60, 61] * 10})
    p = project_from_dataframe(df, 60, recruitment=0, years=5, scenario="none")
    assert p["headcount"][-1] < p["headcount"][0]


def test_stabilize_targeted():
    df = pd.DataFrame({"age": [55, 56, 57, 40]})
    s = recruitment_to_stabilize(df, 60, years=5, scenario="targeted")
    assert s["final_headcount"] == len(df)
