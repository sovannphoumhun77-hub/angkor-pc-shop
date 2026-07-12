from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Product, Order, OrderItem


# ── HOME ──────────────────────────────────────
def home(request):
    import json
    search_query = request.GET.get('q', '').strip()
    selected_category = request.GET.get('category', '').strip()
    products = Product.objects.filter(in_stock=True)
    if search_query:
        products = products.filter(name__icontains=search_query)
    if selected_category:
        products = products.filter(category=selected_category)
    cart = get_cart(request)
    cart_items_json = []
    for pid, qty in cart.items():
        try:
            p = Product.objects.get(pk=int(pid))
            sub = float(p.price * qty)
            img = request.build_absolute_uri(p.image.url) if p.image else ''
            cart_items_json.append({'name': p.name, 'quantity': qty, 'subtotal': sub, 'image': img})
        except:
            pass
    return render(request, 'store/home.html', {
        'products': products,
        'search_query': search_query,
        'selected_category': selected_category,
        'cart_json': json.dumps({'items': cart_items_json}),
        'cart_count': sum(cart.values()),
    })


def search_suggestions(request):
    q = request.GET.get('q', '').strip()
    if len(q) < 2:
        return JsonResponse({'suggestions': []})
    products = Product.objects.filter(name__icontains=q, in_stock=True)[:6]
    suggestions = [{'name': p.name, 'price': str(p.price)} for p in products]
    return JsonResponse({'suggestions': suggestions})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'store/product_detail.html', {'product': product})


# ── CART (session) ────────────────────────────
def get_cart(request):
    return request.session.get('cart', {})


def cart_view(request):
    cart = get_cart(request)
    items, total = [], 0
    for pid, qty in cart.items():
        try:
            p = Product.objects.get(pk=int(pid))
            sub = p.price * qty
            total += sub
            items.append({'product': p, 'quantity': qty, 'subtotal': sub})
        except Product.DoesNotExist:
            pass
    return render(request, 'store/cart.html', {'items': items, 'total': total})


@require_POST
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = get_cart(request)
    pid = str(pk)
    cart[pid] = cart.get(pid, 0) + 1
    request.session['cart'] = cart
    messages.success(request, f'"{product.name}" added to cart!')
    next_url = request.POST.get('next', '/')
    return redirect(next_url)


@require_POST
def remove_from_cart(request, pk):
    cart = get_cart(request)
    cart.pop(str(pk), None)
    request.session['cart'] = cart
    return redirect('cart')


@require_POST
def update_cart(request, pk):
    cart = get_cart(request)
    qty = int(request.POST.get('quantity', 1))
    if qty <= 0:
        cart.pop(str(pk), None)
    else:
        cart[str(pk)] = qty
    request.session['cart'] = cart
    return redirect('cart')


# ── CHECKOUT ──────────────────────────────────
@login_required
def checkout(request):
    cart = get_cart(request)
    if not cart:
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart')
    items, total = [], 0
    for pid, qty in cart.items():
        try:
            p = Product.objects.get(pk=int(pid))
            sub = p.price * qty
            total += sub
            items.append({'product': p, 'quantity': qty, 'subtotal': sub})
        except Product.DoesNotExist:
            pass
    if request.method == 'POST':
        order = Order.objects.create(user=request.user, total_price=total)
        for item in items:
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                quantity=item['quantity'],
                price=item['product'].price,
            )
        request.session['cart'] = {}
        messages.success(request, f'Order #{order.id} placed successfully!')
        return redirect('order_history')
    return render(request, 'store/checkout.html', {'items': items, 'total': total})


# ── ORDER HISTORY ─────────────────────────────
@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at').prefetch_related('items__product')
    return render(request, 'store/order_history.html', {'orders': orders})


# ── JSON API ──────────────────────────────────
@login_required
def api_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at').prefetch_related('items__product')
    data = [{
        'id': o.id,
        'status': o.status,
        'total_price': str(o.total_price),
        'created_at': o.created_at.strftime('%Y-%m-%d %H:%M'),
        'items': [{'product': i.product.name, 'quantity': i.quantity, 'price': str(i.price)} for i in o.items.all()]
    } for o in orders]
    return JsonResponse({'orders': data})


def api_cart_add(request, pk):
    if request.method == 'POST':
        product = get_object_or_404(Product, pk=pk)
        cart = get_cart(request)
        pid = str(pk)
        cart[pid] = cart.get(pid, 0) + 1
        request.session['cart'] = cart
        total_count = sum(cart.values())
        return JsonResponse({'success': True, 'cart_count': total_count, 'message': f'{product.name} added to cart'})
    return JsonResponse({'error': 'POST required'}, status=405)


def api_cart_count(request):
    cart = get_cart(request)
    return JsonResponse({'count': sum(cart.values())})

@login_required
def api_order_count(request):
    from .models import Order
    from django.http import JsonResponse
    pending = Order.objects.filter(status='pending')
    latest = pending.order_by('-created_at').first()
    return JsonResponse({
        'pending_count': pending.count(),
        'latest_order_id': latest.id if latest else None,
    })

# ── CHAT ──────────────────────────────────────
@login_required
def chat_view(request):
    from .models import ChatMessage
    from django.contrib.auth.models import User
    if request.user.is_staff or request.user.is_superuser:
        return redirect('admin_chat')
    if request.method == 'POST':
        message = request.POST.get('message', '').strip()
        if message:
            admin = User.objects.filter(is_superuser=True).first()
            ChatMessage.objects.create(
                sender=request.user,
                receiver=admin,
                message=message,
                is_staff_reply=False
            )
    messages_list = ChatMessage.objects.filter(
        sender=request.user
    ) | ChatMessage.objects.filter(
        receiver=request.user
    )
    messages_list = messages_list.order_by('created_at')
    return render(request, 'store/chat.html', {'chat_messages': messages_list})

@login_required
def admin_chat_view(request):
    from .models import ChatMessage
    from django.contrib.auth.models import User
    if request.method == 'POST':
        message = request.POST.get('message', '').strip()
        user_id = request.POST.get('user_id')
        if message and user_id:
            receiver = User.objects.get(pk=user_id)
            ChatMessage.objects.create(
                sender=request.user,
                receiver=receiver,
                message=message,
                is_staff_reply=True
            )
    users_with_messages = User.objects.filter(
        sent_messages__isnull=False
    ).distinct()
    selected_user = None
    chat_messages = []
    user_id = request.GET.get('user_id') or request.POST.get('user_id')
    if user_id:
        selected_user = User.objects.get(pk=user_id)
        chat_messages = ChatMessage.objects.filter(
            sender=selected_user
        ) | ChatMessage.objects.filter(
            receiver=selected_user
        )
        chat_messages = chat_messages.order_by('created_at')
    return render(request, 'store/admin_chat.html', {
        'users_with_messages': users_with_messages,
        'selected_user': selected_user,
        'chat_messages': chat_messages,
    })
