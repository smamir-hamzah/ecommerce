from django.shortcuts import render,redirect
from django.contrib.auth.decorators import login_required
from .models import Contact,About_us

def profile(request):
    user = request.user
    context = {
        'user': user
    }

    if request.method =='POST':
        user.first_name = request.POST.get('name')
        user.email = request.POST.get('email')
        user.phone = request.POST.get('phone')
        user.address = request.POST.get('address')
        if request.FILES.get('profile_image'):
            user.profile_image = request.FILES.get('profile_image')
        user.save()
        
    return render(
        request,
        'profile.html',
        context,
        )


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

