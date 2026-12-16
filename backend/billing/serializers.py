from rest_framework import serializers

from billing.models import Invoice, InvoiceLineItem


class APIMonthSerializer(serializers.Serializer):
    """The serialiser for the Billing Run Body.

    This only contains a Month. This should be in the format YYYY-DD.
    """
    month = serializers.CharField(max_length=7, allow_blank=False)

    def validate_month(self, value):
        """Validate the month is in the correct form."""
        if "-" not in value:
            raise serializers.ValidationError(
                "Month is not in the valid YYYY-MM form."
            )

        year, month = value.split("-")
        
        try:
            if len(year) != 4:
                raise serializers.ValidationError(
                    "Year component is not a valid length of 4."
                )
            year = int(year)
        except ValueError:
            raise serializers.ValidationError(
                "Year component is not a number."
            )

        try:
            month = int(month)

            if (month <= 0 or month >  12):
                raise serializers.ValidationError(
                    "Month component is not a valid month."
                ) 
        except ValueError:
            raise serializers.ValidationError(
                "Month component is not a number."
            )

        return value


class LineItemSerializer(serializers.ModelSerializer):
    """Serialise a Line Item into the correct shape."""
    daily_rate = serializers.FloatField()
    
    class Meta:
        model = InvoiceLineItem
        fields = [
            "date",
            "daily_rate",
            "hours_worked",
        ]


class InvoiceSerializer(serializers.ModelSerializer):
    """Serialise the Invoice into the correct shape."""
    line_items = LineItemSerializer(many=True)

    class Meta:
        model = Invoice
        fields = [
            "id",
            "company_id",
            "company_name",
            "freelancer_id",
            "freelancer_name",
            "invoice_period",
            "line_items",
            "balance_due",
        ]
