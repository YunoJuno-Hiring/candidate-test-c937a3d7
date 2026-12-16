import datetime

import pytest

from accounts.models import Freelancer
from contracts.models import Contract
from django.contrib.auth.models import User

from billing.views.billing_run import parse_date, calculate_next_month_start


@pytest.mark.parametrize("test_input,expected_output", [
    ("2026-01", datetime.date(2026, 1, 1)),
    ("2026-02", datetime.date(2026, 2, 1)),
    ("2026-03", datetime.date(2026, 3, 1)),
])
def test_parse_date_correct_dates(test_input: str, expected_output: datetime.date):
    """Parse a selection of dates and ensure they create the expected output."""
    assert parse_date(test_input) == expected_output


@pytest.mark.parametrize("test_input", [
    "20206-01",
    "202601",
    "2026-15",
    "2026-44",
    "",
])
def test_parse_date_errors_on_malformed_date(test_input: str):
    """Ensure that the malformed dates create an error."""
    with pytest.raises(ValueError):
        parse_date(test_input)


@pytest.mark.parametrize("test_input,expected_output", [
    (datetime.date(2026, 1, 1), datetime.date(2026, 2, 1)),
    (datetime.date(2026, 4, 1), datetime.date(2026, 5, 1)),
    (datetime.date(2026, 7, 1), datetime.date(2026, 8, 1)),
    (datetime.date(2026, 12, 1), datetime.date(2027, 1, 1)),
])
def test_calculate_next_month_resolves(test_input: datetime.date, expected_output: datetime.date):
    """Ensure that calculate_next_month resolves to the correct date."""
    assert calculate_next_month_start(test_input) == expected_output
