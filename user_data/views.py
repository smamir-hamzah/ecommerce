from django.shortcuts import render,redirect
from django.contrib.auth.decorators import login_required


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