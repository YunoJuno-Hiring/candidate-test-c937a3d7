from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView


from billing.views.billing_run import BillingRunView
from billing.views.invoice_list import InvoiceListView

# --- Stub endpoints ---
# These exist so the wired billing UI behaves correctly. The real monthly
# billing run is part of Task B.


class InvoiceDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)


__all__ = [
    "BillingRunView",
    "InvoiceDetailView",
    "InvoiceListView",
]
