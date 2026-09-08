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
        username = request.POST.get('username', '').strip()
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
    from store.models import Order
    orders = Order.objects.filter(user=request.user).order_by('-created_at').prefetch_related('items__product')
    return render(request, 'dashboard/user.html', {
        'orders': orders,
        'total_orders': orders.count(),
        'completed_orders': orders.filter(status='completed').count(),
    })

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
    import json
    from datetime import timedelta
    from django.utils import timezone
    from django.db.models import Sum, Count, F, DecimalField
    from django.db.models.functions import TruncDate, Coalesce
    from store.models import Product, Order, OrderItem, StockMovement
    from django.contrib.auth.models import User

    if request.method == 'POST' and request.POST.get('form_type') == 'add_product':
        Product.objects.create(
            name=request.POST.get('name', '').strip(),
            brand=request.POST.get('brand', '').strip(),
            category=request.POST.get('category', '').strip(),
            price=request.POST.get('price') or 0,
            cost_price=request.POST.get('cost_price') or 0,
            discount=request.POST.get('discount') or 0,
            stock_quantity=request.POST.get('stock_quantity') or 0,
            ram=request.POST.get('ram', '').strip(),
            cpu=request.POST.get('cpu', '').strip(),
            screen=request.POST.get('screen', '').strip(),
            gpu=request.POST.get('gpu', '').strip(),
            vga=request.POST.get('vga', '').strip(),
            ssd=request.POST.get('ssd', '').strip(),
            image=request.FILES.get('image'),
            in_stock=True,
        )
        messages.success(request, 'Product added successfully!')
        return redirect('admin_dashboard')

    orders = Order.objects.all().order_by('-created_at').prefetch_related('items__product')

    # Pie chart: inventory by brand
    brand_qs = Product.objects.exclude(brand='').values('brand').annotate(count=Count('id')).order_by('-count')
    brand_labels = [b['brand'] for b in brand_qs]
    brand_counts = [b['count'] for b in brand_qs]

    # Line chart: last 30 days sales vs restock cost
    since = timezone.now() - timedelta(days=30)
    sales_qs = (Order.objects.filter(created_at__gte=since, status='completed')
                .annotate(day=TruncDate('created_at'))
                .values('day').annotate(total=Sum('total_price')).order_by('day'))
    restock_qs = (StockMovement.objects.filter(created_at__gte=since)
                  .annotate(day=TruncDate('created_at'))
                  .values('day').annotate(total=Sum(F('quantity') * F('cost_per_unit'))).order_by('day'))

    sales_by_day = {s['day'].isoformat(): float(s['total'] or 0) for s in sales_qs}
    restock_by_day = {r['day'].isoformat(): float(r['total'] or 0) for r in restock_qs}
    all_days = sorted(set(sales_by_day) | set(restock_by_day))
    chart_sales = [sales_by_day.get(d, 0) for d in all_days]
    chart_restock = [restock_by_day.get(d, 0) for d in all_days]

    # Profit/loss (completed orders only)
    total_revenue = 0.0
    total_cost = 0.0
    for item in OrderItem.objects.filter(order__status='completed').select_related('product'):
        total_revenue += float(item.price) * item.quantity
        total_cost += float(item.product.cost_price) * item.quantity
    profit = total_revenue - total_cost

    # Cash flow: money in (completed sales) - money out (restocks)
    total_restock_cost = float(StockMovement.objects.aggregate(
        t=Coalesce(Sum(F('quantity') * F('cost_per_unit'), output_field=DecimalField()), 0, output_field=DecimalField())
    )['t'] or 0)
    cash_flow = total_revenue - total_restock_cost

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
        'brand_labels': json.dumps(brand_labels),
        'brand_counts': json.dumps(brand_counts),
        'chart_labels': json.dumps(all_days),
        'chart_sales': json.dumps(chart_sales),
        'chart_restock': json.dumps(chart_restock),
        'total_revenue': round(total_revenue, 2),
        'total_cost': round(total_cost, 2),
        'profit': round(profit, 2),
        'cash_flow': round(cash_flow, 2),
        'total_restock_cost': round(total_restock_cost, 2),
    })

@login_required
def profile_view(request):
    return render(request, 'store/profile.html')

# ── ADMIN DASHBOARD PAGES ──────────────────────
@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='home')
@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser, login_url='home')
def admin_edit_product(request, pk):
    from django.http import JsonResponse
    from store.models import Product
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'Invalid method'}, status=405)
    try:
        product = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        return JsonResponse({'ok': False, 'error': 'Product not found'}, status=404)

    for field in ['name', 'price', 'stock_quantity', 'ram', 'cpu', 'ssd', 'screen']:
        if field in request.POST:
            value = request.POST.get(field)
            if field in ('price', 'stock_quantity'):
                try:
                    value = float(value) if field == 'price' else int(value)
                except ValueError:
                    return JsonResponse({'ok': False, 'error': f'Invalid value for {field}'}, status=400)
            setattr(product, field, value)
    product.save()
    return JsonResponse({'ok': True})


def admin_analytics(request):
    from django.db.models import Avg
    from store.models import Order, Product, StockMovement

    orders = Order.objects.filter(status='completed').order_by('-created_at')
    restocks = StockMovement.objects.all().order_by('-created_at')

    ledger = []
    for o in orders:
        ledger.append({
            'date': o.created_at,
            'description': f'Order #{o.id} ({o.user.username})',
            'type': 'income',
            'amount': o.total_price,
        })
    for r in restocks:
        cost = r.quantity * r.cost_per_unit
        ledger.append({
            'date': r.created_at,
            'description': f'Restock: {r.product.name} x{r.quantity}',
            'type': 'expense',
            'amount': cost,
        })
    ledger.sort(key=lambda x: x['date'], reverse=True)

    running = 0
    ledger_chrono = sorted(ledger, key=lambda x: x['date'])
    balances = {}
    for row in ledger_chrono:
        if row['type'] == 'income':
            running += float(row['amount'])
        else:
            running -= float(row['amount'])
        balances[id(row)] = running
    for row in ledger:
        row['balance'] = balances[id(row)]

    products = Product.objects.all().order_by('name')

    # Cash flow trend (line) + daily income/expense (bar), last 14 days
    import json
    from datetime import timedelta
    from django.utils import timezone

    since = timezone.now() - timedelta(days=14)
    days = [(since + timedelta(days=i)).date() for i in range(15)]

    daily_income = {d: 0 for d in days}
    daily_expense = {d: 0 for d in days}
    for row in ledger_chrono:
        d = row['date'].date()
        if d in daily_income:
            if row['type'] == 'income':
                daily_income[d] += float(row['amount'])
            else:
                daily_expense[d] += float(row['amount'])

    trend_labels = [d.strftime('%d %b') for d in days]
    trend_income = [round(daily_income[d], 2) for d in days]
    trend_expense = [round(daily_expense[d], 2) for d in days]

    running_bal = 0
    trend_balance = []
    for d in days:
        running_bal += daily_income[d] - daily_expense[d]
        trend_balance.append(round(running_bal, 2))

    context = {
        'ledger': ledger,
        'products': products,
        'avg_order_value': round(orders.aggregate(avg=Avg('total_price'))['avg'] or 0, 2),
        'total_income': sum(r['amount'] for r in ledger if r['type'] == 'income'),
        'total_expense': sum(r['amount'] for r in ledger if r['type'] == 'expense'),
        'trend_labels': json.dumps(trend_labels),
        'trend_income': json.dumps(trend_income),
        'trend_expense': json.dumps(trend_expense),
        'trend_balance': json.dumps(trend_balance),
    }
    return render(request, 'dashboard/analytics.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='home')
@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser, login_url='home')
def add_product_view(request):
    from store.models import Product

    if request.method == 'POST':
        Product.objects.create(
            name=request.POST.get('name', '').strip(),
            brand=request.POST.get('brand', '').strip(),
            category=request.POST.get('category', '').strip(),
            price=request.POST.get('price') or 0,
            cost_price=request.POST.get('cost_price') or 0,
            discount=request.POST.get('discount') or 0,
            stock_quantity=request.POST.get('stock_quantity') or 0,
            ram=request.POST.get('ram', '').strip(),
            cpu=request.POST.get('cpu', '').strip(),
            screen=request.POST.get('screen', '').strip(),
            gpu=request.POST.get('gpu', '').strip(),
            vga=request.POST.get('vga', '').strip(),
            ssd=request.POST.get('ssd', '').strip(),
            image=request.FILES.get('image'),
            in_stock=True,
        )
        messages.success(request, 'Product added successfully!')
        if request.user.is_superuser:
            return redirect('admin_dashboard')
        return redirect('staff_dashboard')

    return render(request, 'dashboard/add_product.html')


def admin_authentication(request):
    from django.contrib.auth.models import User
    
    recent_logins = User.objects.order_by('-last_login')[:10]
    return render(request, 'dashboard/authentication.html', {'recent_logins': recent_logins})


@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='home')
def admin_staff_create(request):
    from django.contrib.auth.models import User, Group
    from django.http import JsonResponse

    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'Invalid method'}, status=405)

    username = request.POST.get('username', '').strip()
    password = request.POST.get('password', '').strip()
    role = request.POST.get('role', '').strip()

    if not username or not password:
        return JsonResponse({'ok': False, 'error': 'Username and password are required'}, status=400)
    if len(password) < 8:
        return JsonResponse({'ok': False, 'error': 'Password must be at least 8 characters'}, status=400)
    if User.objects.filter(username=username).exists():
        return JsonResponse({'ok': False, 'error': 'Username already taken'}, status=400)

    user = User.objects.create_user(username=username, password=password, is_staff=True)

    if role == 'manager':
        group, _ = Group.objects.get_or_create(name='Manager')
        user.groups.add(group)

    return JsonResponse({'ok': True})


@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='home')
def admin_staff_delete(request, pk):
    from django.contrib.auth.models import User
    from django.http import JsonResponse

    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'Invalid method'}, status=405)
    try:
        user = User.objects.get(pk=pk, is_superuser=False, is_staff=True)
    except User.DoesNotExist:
        return JsonResponse({'ok': False, 'error': 'Staff account not found'}, status=404)
    user.delete()
    return JsonResponse({'ok': True})

@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='home')
def admin_calendar(request):
    from datetime import datetime, timedelta
    
    # Mock calendar data
    current_date = datetime.now()
    calendar_days = []
    upcoming_events = [
        {'date': '2024-09-05', 'title': 'Team Meeting'},
        {'date': '2024-09-10', 'title': 'Inventory Check'},
    ]
    
    return render(request, 'dashboard/calendar.html', {
        'current_month': current_date.strftime('%B %Y'),
        'calendar_days': calendar_days,
        'upcoming_events': upcoming_events,
    })

@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='home')
def admin_customer_edit(request, pk):
    from django.contrib.auth.models import User
    from store.models import UserProfile
    from django.http import JsonResponse
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'Invalid method'}, status=405)
    try:
        user = User.objects.get(pk=pk, is_superuser=False)
    except User.DoesNotExist:
        return JsonResponse({'ok': False, 'error': 'Customer not found'}, status=404)

    name = request.POST.get('name', '').strip()
    email = request.POST.get('email', '').strip()
    phone = request.POST.get('phone', '').strip()
    is_active = request.POST.get('is_active') == 'true'

    if name:
        parts = name.split(' ', 1)
        user.first_name = parts[0]
        user.last_name = parts[1] if len(parts) > 1 else ''
    user.email = email
    user.is_active = is_active
    user.save()

    profile, _ = UserProfile.objects.get_or_create(user=user)
    profile.phone = phone or None
    profile.save()

    return JsonResponse({'ok': True})


@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='home')
def admin_customer_delete(request, pk):
    from django.contrib.auth.models import User
    from django.http import JsonResponse
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'Invalid method'}, status=405)
    try:
        user = User.objects.get(pk=pk, is_superuser=False)
    except User.DoesNotExist:
        return JsonResponse({'ok': False, 'error': 'Customer not found'}, status=404)
    user.delete()
    return JsonResponse({'ok': True})


@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='home')
def admin_crm(request):
    from django.contrib.auth.models import User
    from store.models import Order
    
    customers = []
    for user in User.objects.exclude(is_superuser=True)[:10]:
        order_count = Order.objects.filter(user=user).count()
        customers.append({
            'id': user.id,
            'name': user.get_full_name() or user.username,
            'username': user.username,
            'email': user.email,
            'phone': user.userprofile.phone if hasattr(user, 'userprofile') and user.userprofile.phone else '',
            'order_count': order_count,
            'last_order_date': Order.objects.filter(user=user).latest('created_at').created_at if order_count > 0 else None,
            'is_active': user.is_active,
        })
    
    return render(request, 'dashboard/crm.html', {'customers': customers})

@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='home')
def admin_invoice(request):
    from store.models import Order
    
    invoices = []
    for order in Order.objects.all()[:10]:
        invoices.append({
            'number': order.id,
            'customer_name': order.user.get_full_name() or order.user.username,
            'date': order.created_at.strftime('%d %b %Y'),
            'amount': order.total_price,
            'status': order.status,
        })
    
    return render(request, 'dashboard/invoice.html', {'invoices': invoices})

@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='home')
def admin_roles(request):
    from django.contrib.auth.models import User, Group
    
    staff_members = User.objects.filter(is_staff=True).exclude(is_superuser=True)
    admin_count = User.objects.filter(is_superuser=True).count()
    manager_count = User.objects.filter(groups__name='Manager').count()
    staff_count = staff_members.count()
    
    return render(request, 'dashboard/roles.html', {
        'staff_members': staff_members,
        'admin_count': admin_count,
        'manager_count': manager_count,
        'staff_count': staff_count,
    })
