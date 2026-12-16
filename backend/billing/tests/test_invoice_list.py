import pytest

from billing.models import BillingRun, Invoice, InvoiceLineItem


@pytest.fixture
def billing_run(admin_user):
    """Create a billing run for the invoice."""
    return BillingRun.objects.create(user=admin_user)


@pytest.fixture
def invoice(freelancer_user, active_contract, submitted_entry, billing_run):
    """Create an invoice and line item."""
    invoice = Invoice.objects.create(
        date="2026-04",
        contract=active_contract,
        billing_run=billing_run,
    )
    InvoiceLineItem.objects.create(
        invoice=invoice,
        date=submitted_entry.date,
        hours_worked=submitted_entry.hours,
        daily_rate=active_contract.daily_rate,
        timesheet_entry=submitted_entry,
    )
    return invoice


@pytest.mark.django_db
def test_valid_month_shows_invoice(admin_client, invoice):
    """Ensure an invoice appears for a given month."""
    resp = admin_client.get("/api/invoices/", {"month": "2026-04"})
    assert resp.status_code == 200

    assert len(resp.json()) == 1


@pytest.mark.django_db
def test_valid_month_does_not_show_invoice(admin_client, invoice):
    """Ensure an invoice does not appear for a given month without one."""
    resp = admin_client.get("/api/invoices/", {"month": "2026-03"})
    assert resp.status_code == 200

    assert len(resp.json()) == 0



@pytest.mark.django_db
@pytest.mark.parametrize("test_input", [
    "20206-01",
    "202601",
    "2026-15",
    "2026-44",
])
def test_invalid_months_error(test_input, admin_client):
    """Ensure an invoice does not appear for a given month without one."""
    resp = admin_client.get("/api/invoices/", {"month": test_input})
    assert resp.status_code == 400




