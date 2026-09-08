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
        order = Order.objects.create(user=request.user, total_price=total, status='completed')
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
        image = request.FILES.get('image')
        audio = request.FILES.get('audio')
        if message or image or audio:
            admin = User.objects.filter(is_superuser=True).first()
            ChatMessage.objects.create(
                sender=request.user,
                receiver=admin,
                message=message,
                image=image,
                audio=audio,
                is_staff_reply=False
            )
        return redirect('chat')
    messages_list = ChatMessage.objects.filter(
        sender=request.user
    ) | ChatMessage.objects.filter(
        receiver=request.user
    )
    messages_list = messages_list.order_by('created_at')
    visible_messages = []
    for m in messages_list:
        if m.sender == request.user and m.deleted_by_sender:
            continue
        if m.receiver == request.user and m.deleted_by_receiver:
            continue
        visible_messages.append(m)
    return render(request, 'store/chat.html', {'chat_messages': visible_messages})

@login_required
@login_required
def delete_message_view(request, message_id):
    from .models import ChatMessage
    from django.http import JsonResponse
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'Invalid method'}, status=405)
    try:
        msg = ChatMessage.objects.get(pk=message_id)
    except ChatMessage.DoesNotExist:
        return JsonResponse({'ok': False, 'error': 'Not found'}, status=404)

    if request.user != msg.sender and request.user != msg.receiver:
        return JsonResponse({'ok': False, 'error': 'Forbidden'}, status=403)

    delete_type = request.POST.get('delete_type', 'me')

    if delete_type == 'everyone':
        if request.user != msg.sender and not request.user.is_superuser and not request.user.is_staff:
            return JsonResponse({'ok': False, 'error': 'Only the sender can delete for everyone'}, status=403)
        msg.deleted_for_everyone = True
        msg.message = ''
        msg.image = None
        msg.audio = None
        msg.save()
    else:
        if request.user == msg.sender:
            msg.deleted_by_sender = True
        else:
            msg.deleted_by_receiver = True
        msg.save()

    return JsonResponse({'ok': True})


@login_required
def admin_chat_search_users(request):
    from django.contrib.auth.models import User
    from django.http import JsonResponse
    if not (request.user.is_staff or request.user.is_superuser):
        return JsonResponse({'results': []})
    q = request.GET.get('q', '').strip()
    users = User.objects.filter(is_staff=False, is_superuser=False)
    if q:
        from django.db.models import Q
        users = users.filter(Q(username__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q))
    users = users.order_by('username')[:20]
    results = [{
        'id': u.id,
        'name': u.get_full_name() or u.username,
        'username': u.username,
        'photo_url': u.userprofile.photo.url if hasattr(u, 'userprofile') and u.userprofile.photo else None,
    } for u in users]
    return JsonResponse({'results': results})


def admin_chat_view(request):
    from .models import ChatMessage
    from django.contrib.auth.models import User
    if request.method == 'POST':
        message = request.POST.get('message', '').strip()
        image = request.FILES.get('image')
        audio = request.FILES.get('audio')
        user_id = request.POST.get('user_id')
        if (message or image or audio) and user_id:
            receiver = User.objects.get(pk=user_id)
            ChatMessage.objects.create(
                sender=request.user,
                receiver=receiver,
                message=message,
                image=image,
                audio=audio,
                is_staff_reply=True
            )
    users_with_messages = User.objects.filter(
        sent_messages__isnull=False
    ).distinct()
    if request.method == 'POST':
        redirect_user_id = request.POST.get('user_id')
        return redirect(f'/admin-chat/?user_id={redirect_user_id}')
    selected_user = None
    chat_messages = []
    user_id = request.GET.get('user_id') or request.POST.get('user_id')
    if user_id:
        selected_user = User.objects.get(pk=user_id)
        chat_messages_qs = ChatMessage.objects.filter(
            sender=selected_user
        ) | ChatMessage.objects.filter(
            receiver=selected_user
        )
        chat_messages_qs = chat_messages_qs.order_by('created_at')
        chat_messages = []
        for m in chat_messages_qs:
            if m.sender == request.user and m.deleted_by_sender:
                continue
            if m.receiver == request.user and m.deleted_by_receiver:
                continue
            chat_messages.append(m)
    return render(request, 'store/admin_chat.html', {
        'users_with_messages': users_with_messages,
        'selected_user': selected_user,
        'chat_messages': chat_messages,
    })
