from celery import shared_task

from django.conf import settings
from django.core.mail import send_mail
from django.http import HttpResponse
from django.shortcuts import get_object_or_404

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from .models import Payment

@shared_task
def send_payment_email(email, time, tran_id, user_name, phone, address, city, country, product_name, amount, status='success', invoice_id=None):
    from_email = settings.EMAIL_HOST_USER
    recipient_list = [email]

    payment = Payment.objects.get(tran_id=tran_id)
    order = payment.order

    product_lines = ""

    # SAFE ORDER CHECK
    if order:
        for item in order.items.all():
            product_lines += (
                f"{item.product.name} "
                f"(Qty: {item.quantity}) "
                f"= ৳{item.subtotal}\n"
            )
        total_amount = order.total_amount
    else:
        product_lines = f"{product_name}\n"
        total_amount = amount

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

        Products:
        {product_lines}

        Total Amount: ৳ {total_amount}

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
        Products:
        {product_lines}
        Amount Paid: {amount} BDT
        Please try again.
        """
    else:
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
        Products:
        {product_lines}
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
    # 1. Database Optimization: Avoid N+1 queries & handle 404 cleanly
    payment = get_object_or_404(
        Payment.objects.select_related('order').prefetch_related('order__items__product'),
        tran_id=tran_id
    )
    order = payment.order

    # 2. HTTP Response setup
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{tran_id}.pdf"'

    # 3. Document Setup with standard Letter dimensions and margins
    doc = SimpleDocTemplate(
        response,
        pagesize=letter,
        topMargin=36,
        bottomMargin=36,
        leftMargin=36,
        rightMargin=36
    )

    styles = getSampleStyleSheet()

    # --- Typography Styles ---
    brand_style = ParagraphStyle(
        'BrandStyle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=colors.HexColor('#1E293B')  # Slate 800
    )

    tagline_style = ParagraphStyle(
        'TaglineStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#64748B')  # Slate 500
    )

    meta_label = ParagraphStyle(
        'MetaLabel',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#475569')
    )

    meta_value = ParagraphStyle(
        'MetaValue',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#1E293B')
    )

    section_header = ParagraphStyle(
        'SectionHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=colors.HexColor('#0F172A')
    )

    th_style = ParagraphStyle(
        'THStyle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=11,
        textColor=colors.HexColor('#475569')
    )

    td_style = ParagraphStyle(
        'TDStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#334155')
    )

    td_right = ParagraphStyle('TDRight', parent=td_style, alignment=TA_RIGHT)
    th_right = ParagraphStyle('THRight', parent=th_style, alignment=TA_RIGHT)

    elements = []

    # =========================
    # HEADER SECTION (2 Columns)
    # =========================
    header_left = [
        Paragraph("AuraShop", brand_style),
        Spacer(1, 2),
        Paragraph("Premium E-Commerce Platform", tagline_style),
        Paragraph("support@aurashop.com | www.aurashop.com", tagline_style),
    ]

    # Format Status color
    status_text = str(payment.status).upper()
    status_color = "#16A34A" if status_text in ["PAID", "SUCCESS", "COMPLETED"] else "#DC2626"

    header_right = [
        Paragraph("<font size=18 color='#0F172A'><b>INVOICE</b></font>", ParagraphStyle('RAlign', alignment=TA_RIGHT)),
        Spacer(1, 4),
        Paragraph(f"<b>Invoice ID:</b> {payment.invoice_id}", ParagraphStyle('RMeta', alignment=TA_RIGHT, fontSize=9, leading=12, textColor=colors.HexColor('#475569'))),
        Paragraph(f"<b>Date:</b> {payment.time.strftime('%b %d, %Y %I:%M %p')}", ParagraphStyle('RMeta', alignment=TA_RIGHT, fontSize=9, leading=12, textColor=colors.HexColor('#475569'))),
        Paragraph(f"<b>Status:</b> <font color='{status_color}'><b>{status_text}</b></font>", ParagraphStyle('RMeta', alignment=TA_RIGHT, fontSize=9, leading=12)),
    ]

    header_table = Table([[header_left, header_right]], colWidths=[270, 270])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    elements.append(header_table)

    elements.append(Spacer(1, 15))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#E2E8F0'), spaceAfter=15))

    # =========================
    # BILLING & TRANSACTION DETAILS
    # =========================
    customer_info = [
        Paragraph("<b>Billed To:</b>", section_header),
        Spacer(1, 4),
        Paragraph(f"<b>{payment.user_name}</b>", meta_value),
        Paragraph(f"{payment.phone}", meta_value),
        Paragraph(f"{payment.email}", meta_value),
        Paragraph(f"{payment.address}, {payment.city}, {payment.country}", meta_value),
    ]

    payment_info = [
        Paragraph("<b>Payment Details:</b>", section_header),
        Spacer(1, 4),
        Paragraph(f"<b>Transaction ID:</b> {payment.tran_id}", meta_value),
        Paragraph(f"<b>Payment Method:</b> Digital Gateway", meta_value),
    ]

    meta_table = Table([[customer_info, payment_info]], colWidths=[320, 220])
    meta_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    elements.append(meta_table)

    elements.append(Spacer(1, 20))

    # =========================
    # ORDER ITEMS TABLE
    # =========================
    order_data = [
        [
            Paragraph("Item Description", th_style),
            Paragraph("Qty", th_right),
            Paragraph("Unit Price", th_right),
            Paragraph("Subtotal", th_right)
        ]
    ]

    # Dynamically extract items (Cart vs Buy Now fallback)
    if order is not None and hasattr(order, "items"):
        for item in order.items.all():
            order_data.append([
                Paragraph(item.product.name, td_style),
                Paragraph(str(item.quantity), td_right),
                Paragraph(f"BDT {item.price:,.2f}", td_right),
                Paragraph(f"BDT {item.subtotal:,.2f}", td_right)
            ])
    else:
        # Buy Now Single Product fallback
        order_data.append([
            Paragraph(str(payment.product_name), td_style),
            Paragraph("1", td_right),
            Paragraph(f"BDT {payment.amount:,.2f}", td_right),
            Paragraph(f"BDT {payment.amount:,.2f}", td_right)
        ])

    order_table = Table(order_data, colWidths=[260, 60, 110, 110])
    order_table.setStyle(TableStyle([
        # Header Row Styling
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F8FAFC')),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('LINEBELOW', (0, 0), (-1, 0), 1.5, colors.HexColor('#CBD5E1')),
        
        # Row Padding & Grid Lines
        ('TOPPADDING', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
        ('LINEBELOW', (0, 1), (-1, -1), 0.5, colors.HexColor('#F1F5F9')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(order_table)

    elements.append(Spacer(1, 15))

    # =========================
    # TOTAL SUMMARY BOX
    # =========================
    total_style = ParagraphStyle(
        'TotalStyle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=14,
        textColor=colors.HexColor('#0F172A'),
        alignment=TA_RIGHT
    )

    summary_data = [
        [Paragraph("Grand Total:", total_style), Paragraph(f"BDT {payment.amount:,.2f}", total_style)]
    ]

    summary_table = Table(summary_data, colWidths=[380, 160])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F0FDF4')),  # Soft green tint
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#BBF7D0')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(summary_table)

    elements.append(Spacer(1, 35))

    # =========================
    # FOOTER
    # =========================
    footer = Paragraph(
        """
        <b>Thank you for your purchase!</b><br/>
        If you have any questions regarding this invoice, please contact support@aurashop.com.
        """,
        ParagraphStyle(
            'FooterStyle',
            parent=styles['Normal'],
            alignment=TA_CENTER,
            fontSize=9,
            leading=13,
            textColor=colors.HexColor('#94A3B8')
        )
    )
    elements.append(footer)

    doc.build(elements)
    return response