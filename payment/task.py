from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from .views import Payment
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER, TA_RIGHT

@shared_task
def send_payment_email(email ,time, tran_id, user_name,phone,address, city, country, product_name, amount, status='success', invoice_id=None):

    from_email = settings.EMAIL_HOST_USER
    recipient_list = [email]

    if status == 'success':
        subject = 'Payment Successfully Processed'
        message = f"""
        =================================
        PAYMENT RECEIPT
        =================================

        Date: {time}
        Invoice ID: {invoice_id}
        Transaction ID: {tran_id}

        Customer Name: {user_name}
        Contact Number: {phone}
        Address: {address}
        City: {city}
        Country: {country}

        Product: {product_name}
        Amount Paid: {amount} BDT

        Thank you for your purchase.
        """

    elif status == 'failed':
        subject = 'Payment Failed'
        message = f"""
        =================================
        PAYMENT FAILED
        =================================

        Date: {time}
        Invoice ID: {invoice_id}
        Transaction ID: {tran_id}

        Customer Name: {user_name}
        Contact Number: {phone}
        Address: {address}
        City: {city}
        Country: {country}

        Product: {product_name}
        Amount Paid: {amount} BDT

        Please try again.
        """

    else:
        status = 'cancelled'
        subject = 'Payment Cancelled'
        message = f"""
        =================================
        PAYMENT CANCELLED
        =================================

        Date: {time}
        Invoice ID: {invoice_id}
        Transaction ID: {tran_id}

        Customer Name: {user_name}
        Contact Number: {phone}
        Address: {address}
        City: {city}
        Country: {country}

        Product: {product_name}
        Amount Paid: {amount} BDT

        Payment was cancelled.
        """

    send_mail(
    subject,
    message,
    from_email,
    recipient_list,
    fail_silently=False
)




### Invoice ebmail task
@shared_task
def generate_invoice(request, tran_id):
    payment = Payment.objects.get(tran_id=tran_id)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = (
        f'attachment; filename="invoice_{tran_id}.pdf"'
    )

    doc = SimpleDocTemplate(
        response,
        topMargin=30,
        bottomMargin=30,
        leftMargin=40,
        rightMargin=40
    )

    styles = getSampleStyleSheet()

    company_style = ParagraphStyle(
        'CompanyStyle',
        parent=styles['Heading1'],
        alignment=TA_CENTER,
        textColor=colors.HexColor('#2563EB')
    )

    invoice_style = ParagraphStyle(
        'InvoiceStyle',
        parent=styles['Title'],
        alignment=TA_CENTER,
        textColor=colors.HexColor('#111827')
    )

    amount_style = ParagraphStyle(
        'AmountStyle',
        parent=styles['Heading2'],
        alignment=TA_RIGHT,
        textColor=colors.HexColor('#059669')
    )

    elements = []

    # Company Name
    elements.append(
        Paragraph("AuraShop", company_style)
    )

    elements.append(
        Paragraph("Premium E-Commerce Platform", styles['Italic'])
    )

    elements.append(Spacer(1, 15))

    # Invoice Title
    title_table = Table(
        [["INVOICE"]],
        colWidths=[500]
    )

    title_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#2563EB')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 18),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
    ]))

    elements.append(title_table)
    elements.append(Spacer(1, 20))

    # Invoice Information
    invoice_info = [
         ["time", payment.time.strftime('%Y-%m-%d %H:%M:%S')],
        ["Invoice ID", payment.invoice_id],
        ["Transaction ID", payment.tran_id],
        ["Status", payment.status],
        ["Email", payment.email],
    ]

    info_table = Table(invoice_info, colWidths=[150, 350])

    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#EFF6FF')),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1),
         [colors.white, colors.HexColor('#F9FAFB')]),
    ]))

    elements.append(info_table)
    elements.append(Spacer(1, 20))

    # Customer Details
    elements.append(
        Paragraph("<b>Customer Details</b>", styles['Heading2'])
    )

    customer_data = [
        ["Name", payment.user_name],
        ["Phone", payment.phone],
        ["Address",
         f"{payment.address}, {payment.city}, {payment.country}"],
    ]

    customer_table = Table(customer_data, colWidths=[150, 350])

    customer_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#F3F4F6')),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))

    elements.append(customer_table)
    elements.append(Spacer(1, 20))

    # Order Details
    elements.append(
        Paragraph("<b>Order Details</b>", styles['Heading2'])
    )

    order_data = [
        ["Product", "Amount"],
        [payment.product_name, f"৳ {payment.amount}"],
    ]

    order_table = Table(order_data, colWidths=[350, 150])

    order_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563EB')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
    ]))

    elements.append(order_table)

    elements.append(Spacer(1, 25))

    # Total Box
    total_table = Table(
        [["Total Amount", f"৳ {payment.amount}"]],
        colWidths=[350, 150]
    )

    total_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#DCFCE7')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#166534')),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 14),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#22C55E')),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
    ]))

    elements.append(total_table)

    elements.append(Spacer(1, 40))

    # Footer
    footer = Paragraph(
        """
        <para align='center'>
        Thank you for shopping with AuraShop ❤️<br/>
        We appreciate your business and hope to serve you again.
        </para>
        """,
        styles['Normal']
    )

    elements.append(footer)

    doc.build(elements)

    return response
