"""
Test suite for the shared period comparison service.
All 5 cases must pass before Phase 1 is considered complete.
"""
import pytest
from datetime import date
from app.services.period_comparison import get_comparison_periods, get_month_range, DateRange


class TestGetMonthRange:
    def test_regular_month(self):
        r = get_month_range(2025, 3)
        assert r.start == date(2025, 3, 1)
        assert r.end == date(2025, 3, 31)

    def test_february_non_leap(self):
        r = get_month_range(2025, 2)
        assert r.start == date(2025, 2, 1)
        assert r.end == date(2025, 2, 28)

    def test_february_leap_year(self):
        r = get_month_range(2024, 2)
        assert r.start == date(2024, 2, 1)
        assert r.end == date(2024, 2, 29)

    def test_december(self):
        r = get_month_range(2025, 12)
        assert r.start == date(2025, 12, 1)
        assert r.end == date(2025, 12, 31)


class TestGetComparisonPeriods:
    def test_offset_1_month(self):
        """offset=1 -> previous month"""
        current, comparison = get_comparison_periods(date(2025, 3, 15), offset_months=1)
        assert current.start == date(2025, 3, 1)
        assert current.end == date(2025, 3, 31)
        assert comparison.start == date(2025, 2, 1)
        assert comparison.end == date(2025, 2, 28)

    def test_offset_12_months(self):
        """offset=12 -> same month last year"""
        current, comparison = get_comparison_periods(date(2025, 6, 1), offset_months=12)
        assert current.start == date(2025, 6, 1)
        assert comparison.start == date(2024, 6, 1)
        assert comparison.end == date(2024, 6, 30)

    def test_offset_arbitrary(self):
        """offset=6 -> 6 months back"""
        current, comparison = get_comparison_periods(date(2025, 9, 10), offset_months=6)
        assert current.start == date(2025, 9, 1)
        assert comparison.start == date(2025, 3, 1)
        assert comparison.end == date(2025, 3, 31)

    def test_boundary_january_offset_1(self):
        """Edge case: January - 1 month = December of previous year"""
        current, comparison = get_comparison_periods(date(2025, 1, 31), offset_months=1)
        assert current.start == date(2025, 1, 1)
        assert current.end == date(2025, 1, 31)
        assert comparison.start == date(2024, 12, 1)
        assert comparison.end == date(2024, 12, 31)

    def test_boundary_january_offset_12(self):
        """offset=12 from January 2025 -> January 2024"""
        current, comparison = get_comparison_periods(date(2025, 1, 1), offset_months=12)
        assert comparison.start == date(2024, 1, 1)
        assert comparison.end == date(2024, 1, 31)

    def test_invalid_offset_raises(self):
        """offset < 1 must raise ValueError"""
        with pytest.raises(ValueError):
            get_comparison_periods(date(2025, 3, 1), offset_months=0)

    def test_reference_date_uses_year_month_only(self):
        """Day part of reference_date must not affect the result"""
        _, comp1 = get_comparison_periods(date(2025, 5, 1), offset_months=1)
        _, comp2 = get_comparison_periods(date(2025, 5, 31), offset_months=1)
        assert comp1 == comp2
