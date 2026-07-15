"""
Shared period comparison service.
Used by Phase 1 dashboard, Phase 5 KPI reports, and Phase 6 device analysis.
Never hardcode offsets — always parameterize via offset_months.
"""
from dataclasses import dataclass
from datetime import date
from dateutil.relativedelta import relativedelta


@dataclass(frozen=True)
class DateRange:
    """Inclusive date range for a calendar month."""
    start: date  # First day of the month
    end: date    # Last day of the month

    def __str__(self) -> str:
        return f"{self.start.strftime('%m/%Y')}"


def get_month_range(year: int, month: int) -> DateRange:
    """Return the DateRange (start, end) for a given year/month."""
    start = date(year, month, 1)
    # Last day: first day of next month minus 1 day
    end = (start + relativedelta(months=1)) - relativedelta(days=1)
    return DateRange(start=start, end=end)


def get_comparison_periods(
    reference_date: date,
    offset_months: int = 1,
) -> tuple[DateRange, DateRange]:
    """
    Return (current_period, comparison_period) based on reference_date and offset.

    Args:
        reference_date: The month to treat as 'current'. Uses year+month only.
        offset_months:  How many months back the comparison period is.
                        1  = previous month
                        12 = same month last year
                        n  = any arbitrary offset

    Returns:
        Tuple of (current DateRange, comparison DateRange).

    Example:
        reference_date=2025-03-15, offset_months=1
        -> current=(2025-03-01, 2025-03-31), comparison=(2025-02-01, 2025-02-28)

        reference_date=2025-03-15, offset_months=12
        -> current=(2025-03-01, 2025-03-31), comparison=(2024-03-01, 2024-03-31)
    """
    if offset_months < 1:
        raise ValueError(f"offset_months must be >= 1, got {offset_months}")

    current = get_month_range(reference_date.year, reference_date.month)
    comparison_start = current.start - relativedelta(months=offset_months)
    comparison = get_month_range(comparison_start.year, comparison_start.month)

    return current, comparison


def format_period_label(period: DateRange) -> str:
    """Human-readable label for a period, e.g. '03/2025'."""
    return period.start.strftime("%m/%Y")
