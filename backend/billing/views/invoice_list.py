
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from billing.models import Invoice
from billing.serializers import APIMonthSerializer

class InvoiceListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Return the user's company's invoices for the given month.
        
        Takes a URL param called "month" in the following format:
        "2026-12"
        """
        serialized_data = APIMonthSerializer(data=request.GET)
        if not serialized_data.is_valid():
            return Response([], status.HTTP_400_BAD_REQUEST)

        return Response([
            {"id": inv.id, "name": str(inv)}
            for inv in Invoice.objects.filter(
                contract__company=request.user.company_admin.company,
                date=serialized_data["month"].value
            )
        ])
