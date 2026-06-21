from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.contrib import messages
from django.urls import reverse
from urllib.parse import quote
from cart_storage.models import Cart


def login_view(request):
    next_url = request.GET.get('next') or request.POST.get('next') or request.session.get('auth_next')
    next_url = next_url if next_url else None  # Convert empty strings to None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        next_url = (request.POST.get('next') or request.session.get('auth_next')) or None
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
                login_url = reverse('login_view')
                if next_url:
                    login_url = f"{login_url}?next={quote(next_url, safe='')}"
                return redirect(login_url)

            login(request, user)
            Cart.get_cart(request)

            if user.is_superuser:
                return redirect('admin:index')
            if next_url:
                request.session.pop('auth_next', None)
                return redirect(next_url)
            return redirect('ecommerce')

        messages.error(request, 'Invalid username or password')
        login_url = reverse('login_view')
        if next_url:
            login_url = f"{login_url}?next={quote(next_url, safe='')}"
        return redirect(login_url)

    return render(request, 'login_view.html', {'next': next_url})


#### Logout
def logout_view(request):
    logout(request)
    return redirect('login_view')   