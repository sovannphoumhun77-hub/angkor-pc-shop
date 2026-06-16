from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .forms import RegisterForm

def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}!')
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'store/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return _redirect_by_role(request.user)
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return _redirect_by_role(user)
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'store/login.html', {'next': request.GET.get('next', '')})

def _redirect_by_role(user):
    if user.is_superuser:
        return redirect('admin_dashboard')
    elif user.is_staff:
        return redirect('staff_dashboard')
    else:
        return redirect('user_dashboard')

def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')

@login_required
def user_dashboard(request):
    return render(request, 'dashboard/user.html')

@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser, login_url='home')
def staff_dashboard(request):
    from store.models import Product
    from django.contrib.auth.models import User
    return render(request, 'dashboard/staff.html', {
        'total_products': Product.objects.count(),
        'total_users': User.objects.count(),
        'low_stock': Product.objects.filter(in_stock=False).count(),
    })

@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='home')
def admin_dashboard(request):
    from store.models import Product
    from django.contrib.auth.models import User
    return render(request, 'dashboard/admin.html', {
        'total_products': Product.objects.count(),
        'total_users': User.objects.count(),
        'low_stock': Product.objects.filter(in_stock=False).count(),
        'in_stock': Product.objects.filter(in_stock=True).count(),
        'recent_users': User.objects.order_by('-date_joined')[:5],
        'products': Product.objects.order_by('-id')[:5],
    })

@login_required
def profile_view(request):
    return render(request, 'store/profile.html')
