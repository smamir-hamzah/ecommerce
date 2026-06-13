from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.core.mail import send_mail
import random
import uuid
from django.conf import settings
from sslcommerz_lib import SSLCOMMERZ 
from django.views.decorators.csrf import csrf_exempt
from django.urls import reverse
from .models import Payment
from product.models import Product
from django.http import HttpResponse
from reportlab.pdfgen import canvas





def buy_now(request,slug):
         
        print(request.user.email)
        
        product = Product.objects.get(
            slug=slug
        )
        user = request.user
        request.session['payment_email'] = user.email

        tran_id = random.randint(
            100000,
            999999
        )

        settings_data = {
            'store_id':'cozem6a05bed6a1478',
            'store_pass':'cozem6a05bed6a1478@ssl',
            'issandbox': True
        }

        sslcommez = SSLCOMMERZ(settings_data)

        post_body = {
            'total_amount' : product.price,
            'currency' : "BDT",
            'tran_id' : tran_id,

            'success_url' :request.build_absolute_uri(reverse('pysuccess')) + f'?email={user.email}',

            'fail_url' : request.build_absolute_uri(reverse('pyfail')),

            'cancel_url' : request.build_absolute_uri(reverse('pycancle')),

            'emi_option' : 0,
            'cus_name' : user.first_name,
            'cus_email' : user.email,
            'cus_phone' : user.phone,
            'cus_add1' : user.address,
            'cus_city' : "Dhaka",
            'cus_country' : "Bangladesh",
            'shipping_method' : "NO",
            'multi_card_name' : "",
            'num_of_item' : 1,
            'product_name' : product.name,
            'product_category' : product.subcategory.name,
            'product_profile' : "general",
        }

        response = sslcommez.createSession(post_body)

        return redirect(response['GatewayPageURL'])




def send_payment_email(email, tran_id, amount, status ,invoice_id=None):

    from_email = settings.EMAIL_HOST_USER
    recipient_list = [email]

    if status == 'success':
        subject = 'Payment Successfully Processed'
        message = f'Transaction ID: {tran_id}\nAmount Paid: {amount} BDT\nInvoice ID: {invoice_id}\nThank you for your purchase! Your payment was successful.'

    elif status == 'fail':
        subject = 'Payment Failed'
        message = f'Transaction ID: {tran_id}\nAmount: {amount} BDT\nPlease try again.'

    else:
        subject = 'Payment Cancelled'
        message = f'Transaction ID: {tran_id}\nAmount: {amount} BDT\nPayment was cancelled.'

    send_mail(
    subject,
    message,
    from_email,
    recipient_list,
    fail_silently=False
)

    


    

@csrf_exempt
def pysuccess(request):
    email = request.GET.get('email')
    payment = None

    if request.method == 'POST':
        tran_id = request.POST.get('tran_id')
        amount = request.POST.get('amount')
        invoice_id = f'INV-{uuid.uuid4().hex[:8].upper()}'
        payment = Payment.objects.create(
            email=email,
            amount=amount,
            tran_id=tran_id,
            status='success',
            invoice_id=invoice_id,
        )
        
        print(email)
        print(tran_id)
        print(amount)
        
        send_payment_email(email, tran_id, amount, status='success', invoice_id=invoice_id)

    return render(request, 'pysuccess.html', {'payment': payment})



@csrf_exempt
def pyfail(request):
    email = request.session.get('payment_email')
    if request.method == 'POST':
        tran_id = request.POST.get('tran_id')
        amount = request.POST.get('amount')

        Payment.objects.create(
            email = email,
            amount = amount,
            tran_id = tran_id,
            status = 'fail'
            
        )
        send_payment_email(email, tran_id, amount, status='fail')  
    return render(request, 'pyfail.html')


@csrf_exempt
def pycancle(request):
    if request.method == 'POST':
        email = request.POST.get('cus_email')
        tran_id = request.POST.get('tran_id')
        amount = request.POST.get('amount')
        send_payment_email(email, tran_id, amount, status='cancel')  
    return render(request, 'pycancle.html')



from django.http import HttpResponse
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

def generate_invoice(request, tran_id):
    payment = Payment.objects.get(tran_id=tran_id)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = (
        f'attachment; filename="invoice_{tran_id}.pdf"'
    )

    # Create PDF document
    doc = SimpleDocTemplate(response)

    # Styles
    styles = getSampleStyleSheet()

    # PDF elements
    elements = []

    # Title
    title = Paragraph(
        "<b>INVOICE</b>",
        styles['Title']
    )
    elements.append(title)

    elements.append(Spacer(1, 20))

    # Customer Information
    customer_info = Paragraph(
        f"""
        <b>Invoice ID:</b> {payment.invoice_id}<br/>
        <b>Transaction ID:</b> {payment.tran_id}<br/>
        <b>Email:</b> {payment.email}<br/>
        <b>Status:</b> {payment.status}
        """,
        styles['Normal']
    )

    elements.append(customer_info)
    elements.append(Spacer(1, 20))

    # Table Data
    data = [
        ["Description", "Amount"],
        ["Order Payment", f"{payment.amount} BDT"],
    ]

    table = Table(data, colWidths=[300, 150])

    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563EB')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),

        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),

        ('GRID', (0, 0), (-1, -1), 1, colors.black),

        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),

        ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
    ]))

    elements.append(table)

    elements.append(Spacer(1, 20))

    # Total
    total = Paragraph(
        f"<b>Total Amount:</b> {payment.amount} BDT",
        styles['Heading2']
    )

    elements.append(total)

    elements.append(Spacer(1, 30))

    # Footer
    footer = Paragraph(
        "Thank you for shopping with us!",
        styles['Italic']
    )

    elements.append(footer)

    # Build PDF
    doc.build(elements)

    return response

# def generate_invoice(request, tran_id):
#     payment = Payment.objects.get(tran_id=tran_id)

#     response = HttpResponse(content_type='application/pdf')
#     response['Content-Disposition'] = (
#         f'attachment; filename="invoice_{tran_id}.pdf"'
#     )

#     p = canvas.Canvas(response)

#     p.setFont("Helvetica-Bold", 18)
#     p.drawString(100, 800, "INVOICE")

#     p.setFont("Helvetica", 12)
#     p.drawString(100, 760, f"Invoice No: {payment.invoice_id}")
#     p.drawString(100, 740, f"Transaction ID: {payment.tran_id}")
#     p.drawString(100, 720, f"Customer Email: {payment.email}")
#     p.drawString(100, 700, f"Amount: {payment.amount} BDT")
#     p.drawString(100, 680, f"Status: {payment.status}")

#     p.drawString(100, 630, "Thank you for your purchase.")

#     p.showPage()
#     p.save()

#     return response