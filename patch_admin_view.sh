#!/bin/bash
set -e

echo "==> Patching accounts/views.py (admin_dashboard: charts, profit/loss, add product)..."
python3 - <<'EOF'
path = "accounts/views.py"
with open(path, "r") as f:
    content = f.read()

old_func_marker = "@login_required\n@user_passes_test(lambda u: u.is_superuser, login_url='home')\ndef admin_dashboard(request):"
if old_func_marker not in content:
    raise SystemExit("Could not find admin_dashboard function start - aborting, check manually.")

# Find the whole old function (from marker to the next top-level 'def ' at column 0, or end of file)
start = content.index(old_func_marker)
rest = content[start + len(old_func_marker):]
# find next function definition at col 0
import re
m = re.search(r"\n@login_required\n", rest)
if m:
    end = start + len(old_func_marker) + m.start() + 1
else:
    end = len(content)

new_func = '''@login_required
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

'''

content = content[:start] + new_func + content[end:]

with open(path, "w") as f:
    f.write(content)

print("accounts/views.py admin_dashboard updated.")
EOF

echo "✅ views.py patched."
