from django.template import context
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Category,Product,Contact,About_us,Subcategory


@login_required
def ecommerce(request):
    categories = Category.objects.prefetch_related('subcategories__products')

    context = {
        'categories' : categories
    }
    return render (
        request,
        'ecommerce.html',
        context,
    )

@login_required
def subcategory_products(request, slug):
    subcategory = get_object_or_404(Subcategory, slug=slug)
    products = subcategory.products.all()

    context = {
        'subcategory': subcategory,
        'products': products,
    }
    return render(request, 'subcategory_products.html', context)

@login_required
def product_details(request , slug):

    product = get_object_or_404(Product,slug=slug)
    context = {
        'product':product
    }
    return render(request,'product_details.html',context)

def about_us(request):
    about=About_us.objects.all()
    context={
        'about':about
    }
    return render(request,'about_us.html',context)


@login_required
def contact_us(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        contact = Contact.objects.create(
            name = name,
            email = email,
            subject = subject,
            message = message
        )
        contact.save()
    return render(request,'contact_us.html')



