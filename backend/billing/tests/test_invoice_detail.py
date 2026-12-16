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
def test_valid_invoice_id_renders_invoice(admin_client, invoice):
    """Ensure an invoice json is correct."""
    resp = admin_client.get(f"/api/invoices/{invoice.id}/")
    assert resp.status_code == 200

    result = resp.json()
    assert len(result["line_items"]) == 1


@pytest.mark.django_db
@pytest.mark.parametrize("test_input", [
    "",
    "1",
    "fd1daca0-24ec-4014-8ee4-332435392952",
    "fd1daca0-24ec-4014-8ee4-3324353929522",
    "fd1daca0-24ec-4014-8ee4-33243539295",
    "fd1daca0-24ec40148ee4332435392954"
])
def test_invalid_invoice_id_gives_404(test_input, admin_client, invoice):
    """Ensure an invoice json is correct."""
    resp = admin_client.get(f"/api/invoices/{test_input}/")
    assert resp.status_code == 404
