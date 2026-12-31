"""Tests for the narrow sign and its results on other wars."""

from pathlib import Path

import pytest

from osint_monitor.theaters import score_theaters, staff_out

HISTORY = Path(__file__).parent.parent / "history" / "theaters.csv.gz"


@pytest.mark.parametrize("slug, expected", [
    ("us-orders-nonessential-embassy-staff-to-leave-baghdad", True),
    ("britain-withdrawing-some-embassy-staff-from-ukraine", True),
    ("syria-evacuation-rebel-besieged-towns-idlib-complete", False),
    ("total-pulls-out-of-iranian-oil-project", False),
])
def test_staff_out_keeps_official_departures_and_drops_noise(slug, expected):
    assert staff_out(f"https://a.com/2026/{slug}") is expected


def test_published_result_the_sign_fails_outside_iran():
    results = [r for r in score_theaters(HISTORY) if r.opening]
    iran = [r for r in results if r.theater == "Iran"]
    others = [r for r in results if r.theater != "Iran"]
    assert all(r.week for r in iran) and len(others) == 9
    assert [r.theater for r in others if r.week] == ["Ukraine"]
    assert [r.theater for r in others if r.month] == ["Ukraine", "Lebanon"]
