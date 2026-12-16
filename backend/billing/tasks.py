from django.core.mail import EmailMessage
from django_tasks import task
from rest_framework.renderers import JSONRenderer

from billing.models import EmailStatus
from billing.serializers import InvoiceSerializer

@task
def send_email_invoice(id: str):
    """Render the invoice and send the email to the company and freelancer."""
    status, _ = EmailStatus.objects.get_or_create(
        invoice_id=id,
        defaults={
            "tries": 1,
            "status": EmailStatus.STATUS_READY
        }
    )

    invoice = status.invoice
    serializer = InvoiceSerializer(invoice)

    sent_status = EmailMessage(
        subject=str(invoice),
        body=JSONRenderer().render(serializer.data).decode("utf-8"),
        to=[invoice.contract.company.billing_email],
        bcc=[invoice.contract.freelancer.user.email],
    ).send()

    if sent_status == 0:
        status.status = EmailStatus.STATUS_ERROR
        if status.tries < 3:
            status.tries += 1
            send_email_invoice.enqueue(id=id)
    else:
        status.status = EmailStatus.STATUS_SENT

    status.save()
