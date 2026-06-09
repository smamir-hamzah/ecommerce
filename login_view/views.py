from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.contrib import messages


def login_view (request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(
            request,
            username=username,
            password=password,
        )

        if user is not None:
            if not user.is_superuser and not user.is_verified:
                messages.warning(
                    request,
                    'Account not verified',
                )
                return redirect('login_view')

            login(request, user)
            if user.is_superuser:
                return redirect('admin:index')
            elif user.is_customer:
                return redirect('ecommerce')

            return redirect('login_view')
        else:
            messages.error(request,'Ivalid username or password')
            return redirect('login_view')

    return render (request,'login_view.html')


#### Logout
def logout_view(request):
    logout(request)
    return redirect('login_view')   