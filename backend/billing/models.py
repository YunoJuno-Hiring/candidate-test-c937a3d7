import uuid

from django.db import models
from django.contrib.auth import get_user_model

from contracts.models import Contract, TimesheetEntry

# Billing models live here.
#
# Task B implements the monthly billing run: one Invoice per
# Company × Freelancer × month, idempotent, delivered via email.
# The Invoice model (and any line-item model) belongs in this file.

class BillingRun(models.Model):
    """The billing run database table.

    This table marks when a billing run was made, and which invoices it created.
    """

    user = models.ForeignKey(
        get_user_model(),
        on_delete=models.CASCADE
    )
    created = models.DateTimeField(auto_now_add=True)


class Invoice(models.Model):
    """The Invoice database table.

    This table is the single source of truth for an invoice for a given period.
    It holds the information  which is needed to build a static invoice.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.CharField(max_length=7, null=False, blank=False)
    contract = models.ForeignKey(
        Contract,
        on_delete=models.CASCADE,
        related_name="invoices"
    )
    billing_run = models.ForeignKey(
        BillingRun,
        on_delete=models.CASCADE,
        related_name="invoices"
    )
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Additional properties around how the underlying table should behave."""
        unique_together = ("date", "contract")

    def __str__(self) -> str:
        """Show the String representation of the model."""
        return f"Invoice: {self.date} - {self.contract.freelancer.name} @ {self.contract.company.name}"


class InvoiceLineItem(models.Model):
    """The invoice line item database table.

    This table encodes a timesheet's values into the invoice, such that future
    changes do not affect billing information.
    """

    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name="line_items",
    ) # Link to the Invoice.
    date = models.DateField()
    hours_worked = models.DecimalField(max_digits=5, decimal_places=2)
    daily_rate = models.DecimalField(max_digits=8, decimal_places=2)
    timesheet_entry = models.OneToOneField(
        TimesheetEntry,
        on_delete=models.CASCADE,
        related_name="line_item",
    )
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        """Show the String representation of the model."""
        return f"Line Item {self.date} for {self.invoice}"

