import datetime
import io

from contracts.models import TimesheetEntry
from django.db import transaction
from rest_framework import status
from rest_framework.parsers import JSONParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from billing.models import BillingRun, Invoice, InvoiceLineItem, EmailStatus
from billing.serializers import APIMonthSerializer
from billing.tasks import send_email_invoice

class BillingRunView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Run billing for the given month.
        
        Takes a JSON body of the following format:
        ```json
        {
            "month": "2026-12"
        }
        ```
        """
        json_body = JSONParser().parse(io.BytesIO(request.body))
        serialized_data = APIMonthSerializer(data=json_body)

        if not serialized_data.is_valid():
            return Response({
                'run_id': 'stub',
                'invoices_generated': 0,
                'status': 'completed',
            }, status.HTTP_400_BAD_REQUEST)

        month_date = parse_date(serialized_data.validated_data["month"])
        next_month = calculate_next_month_start(month_date)

        billing_run = BillingRun.objects.create(user=request.user)
        created_invoice_ids: set[str] = set()

        with transaction.atomic():
            for timesheet in TimesheetEntry.objects.filter(
                contract__company=request.user.company_admin.company,
                date__gte=month_date,
                date__lt=next_month,
                status=TimesheetEntry.STATUS_APPROVED,
            ).prefetch_related():
                invoice, created = Invoice.objects.get_or_create(
                    date=serialized_data.validated_data["month"],
                    contract=timesheet.contract,
                    defaults={
                        "billing_run": billing_run
                    }
                )
                if created:
                    created_invoice_ids.add(invoice.id)
                elif invoice.id not in created_invoice_ids:
                    # This check ensures that invoices created today get updated
                    # but previous invoices don't change.
                    continue

                InvoiceLineItem.objects.get_or_create(
                    invoice=invoice,
                    date=timesheet.date,
                    timesheet_entry=timesheet,
                    defaults={
                        "hours_worked": timesheet.hours,
                        "daily_rate": timesheet.contract.daily_rate,
                    }
                )

        for new_invoice in created_invoice_ids:
            send_email_invoice.enqueue(id=str(new_invoice))

        status_code = status.HTTP_201_CREATED if len(created_invoice_ids) > 0 else status.HTTP_200_OK
        return Response({
            'run_id': billing_run.id,
            'invoices_generated': billing_run.invoices.count(),
            'status': 'completed',
        }, status_code)


def parse_date(month: str) -> datetime.date:
    """Parse a given month into a date."""
    return datetime.datetime.strptime(month, "%Y-%m").date()


def calculate_next_month_start(month: datetime.date) -> datetime.date:
    """Calculate the next month's start date."""
    year = month.year
    next_month = month.month + 1

    if next_month > 12:
        next_month %= 12
        year += 1
    
    return datetime.date(year, next_month, 1)