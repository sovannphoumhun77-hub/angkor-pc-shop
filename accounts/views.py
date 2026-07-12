from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .forms import RegisterForm
from store.models import UserProfile

def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('phone', '').strip()
        password = request.POST.get('password', '').strip()
        name = request.POST.get('name', '').strip()
        if not username or not password:
            messages.error(request, 'Please fill in all fields.')
            return render(request, 'store/register.html')
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken. Please choose another.')
            return render(request, 'store/register.html')
        user = User.objects.create_user(username=username, password=password)
        if name:
            parts = name.split(' ', 1)
            user.first_name = parts[0]
            user.last_name = parts[1] if len(parts) > 1 else ''
            user.save()
        photo = request.FILES.get('photo')
        UserProfile.objects.create(user=user, photo=photo)
        login(request, user)
        messages.success(request, f'Welcome, {user.username}!')
        return redirect('home')
    return render(request, 'store/register.html')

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
    from store.models import Product, Order
    from django.contrib.auth.models import User
    orders = Order.objects.all().order_by('-created_at').prefetch_related('items__product')
    return render(request, 'dashboard/staff.html', {
        'total_products': Product.objects.count(),
        'total_users': User.objects.count(),
        'low_stock': Product.objects.filter(in_stock=False).count(),
        'orders': orders,
        'total_orders': orders.count(),
        'pending_orders': orders.filter(status='pending').count(),
    })

@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='home')
def admin_dashboard(request):
    from store.models import Product, Order
    from django.contrib.auth.models import User
    orders = Order.objects.all().order_by('-created_at').prefetch_related('items__product')
    return render(request, 'dashboard/admin.html', {
        'total_products': Product.objects.count(),
        'total_users': User.objects.count(),
        'low_stock': Product.objects.filter(in_stock=False).count(),
        'in_stock': Product.objects.filter(in_stock=True).count(),
        'recent_users': User.objects.order_by('-date_joined')[:5],
        'products': Product.objects.order_by('-id')[:5],
        'orders': orders,
        'total_orders': orders.count(),
        'pending_orders': orders.filter(status='pending').count(),
    })

@login_required
def profile_view(request):
    return render(request, 'store/profile.html')
