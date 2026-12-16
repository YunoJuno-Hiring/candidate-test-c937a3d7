
from django.core import mail
import pytest

from billing.models import Invoice, EmailStatus


@pytest.mark.django_db
def test_valid_month_creates_invoice(admin_client, submitted_entry):
    """Ensure a successful request makes an invoice."""
    resp = admin_client.post("/api/billing/runs/", {"month": "2026-04"}, format="json")
    assert resp.status_code == 201

    total_invoices = Invoice.objects.all()
    assert total_invoices.count() == 1
    
    invoice = total_invoices.first()
    assert invoice.line_items.count() == 1

    assert len(mail.outbox) == 1
    email_status = EmailStatus.objects.get()
    assert email_status.status == EmailStatus.STATUS_SENT


@pytest.mark.django_db
def test_multiple_requests_remain_idempotent(admin_client, submitted_entry):
    """Ensure that multiple billing requests for a month does nothing."""
    resp = admin_client.post("/api/billing/runs/", {"month": "2026-04"}, format="json")
    assert resp.status_code == 201

    total_invoices = Invoice.objects.all()
    assert total_invoices.count() == 1

    # Second time
    resp = admin_client.post("/api/billing/runs/", {"month": "2026-04"}, format="json")
    assert resp.status_code == 200

    total_invoices = Invoice.objects.all()
    assert total_invoices.count() == 1


@pytest.mark.django_db
@pytest.mark.parametrize("test_input", [
    "20206-01",
    "202601",
    "2026-15",
    "2026-44",
    "",
])
def test_errors_on_invalid_dates(test_input, admin_client, submitted_entry):
    """Ensure that invalid dates error instead of creating invoices."""
    resp = admin_client.post("/api/billing/runs/", {"month": test_input}, format="json")
    assert resp.status_code == 400

    total_invoices = Invoice.objects.all()
    assert total_invoices.count() == 0
