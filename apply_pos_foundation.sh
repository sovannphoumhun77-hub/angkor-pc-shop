#!/bin/bash
set -e

echo "==> Writing store/models.py (adds POS fields + StockMovement)..."
cat > store/models.py <<'MODELS_EOF'
from django.db import models
from django.contrib.auth.models import User


class Product(models.Model):
    name = models.CharField(max_length=200)
    brand = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    cost_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=5, decimal_places=2, default=0)  # percent
    image = models.ImageField(upload_to="products/")
    category = models.CharField(max_length=100, blank=True)
    in_stock = models.BooleanField(default=True)
    stock_quantity = models.PositiveIntegerField(default=0)

    # Spec fields
    ram = models.CharField(max_length=100, blank=True)
    cpu = models.CharField(max_length=100, blank=True)
    screen = models.CharField(max_length=100, blank=True)
    gpu = models.CharField(max_length=100, blank=True)
    vga = models.CharField(max_length=100, blank=True)
    ssd = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.name

    @property
    def final_price(self):
        if self.discount:
            return self.price - (self.price * self.discount / 100)
        return self.price

    @property
    def profit_margin(self):
        return self.final_price - self.cost_price


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20, unique=True, blank=True, null=True)
    photo = models.ImageField(upload_to='profiles/', blank=True, null=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"Order #{self.id} by {self.user.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"


class StockMovement(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stock_movements')
    quantity = models.PositiveIntegerField()
    cost_per_unit = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    note = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Restock: {self.quantity} x {self.product.name}"

    @property
    def total_cost(self):
        return self.quantity * self.cost_per_unit


class ChatMessage(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages', null=True, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    is_staff_reply = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.sender.username}: {self.message[:30]}"
MODELS_EOF
echo "models.py written."

echo "==> Fixing register_view (username instead of phone)..."
python3 - <<'EOF'
path = "accounts/views.py"
with open(path, "r") as f:
    content = f.read()

old = "username = request.POST.get('phone', '').strip()"
new = "username = request.POST.get('username', '').strip()"
if old in content:
    content = content.replace(old, new)
    with open(path, "w") as f:
        f.write(content)
    print("accounts/views.py updated: now reads 'username' field, not 'phone'.")
else:
    print("Expected line not found - views.py may have changed. Skipped, check manually.")
EOF

echo "==> Writing fixed register.html (Angkor PC Shop branding, real username field)..."
cat > store/templates/store/register.html <<'REGISTER_EOF'
{% load static %}
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Register - Angkor PC Shop</title>
  <link rel="stylesheet" href="{% static 'store/style.css' %}">
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">
</head>
<body>
  <div class="auth-wrap">
    <div class="auth-left">
      <div class="auth-brand">
        <h1>Angkor PC Shop</h1>
        <p>COMPUTER & TECHNOLOGY STORE</p>
        <div class="auth-tagline">Cambodia's trusted tech supplier</div>
      </div>
      <div class="auth-features">
        <div class="auth-feature"><i class="fa-solid fa-truck-fast"></i><span>Fast Delivery</span></div>
        <div class="auth-feature"><i class="fa-solid fa-shield-halved"></i><span>Genuine Products</span></div>
        <div class="auth-feature"><i class="fa-solid fa-tags"></i><span>Best Prices</span></div>
      </div>
    </div>
    <div class="auth-right">
      <div class="auth-card">
        <div class="auth-card-icon"><i class="fa-solid fa-user-plus"></i></div>
        <h2>Create Account</h2>
        <p class="auth-subtitle">Join Angkor PC Shop today</p>
        {% if messages %}
          {% for msg in messages %}
            <div class="auth-error"><i class="fa-solid fa-circle-exclamation"></i> {{ msg }}</div>
          {% endfor %}
        {% endif %}
        <form method="post" enctype="multipart/form-data">
          {% csrf_token %}
          <div class="auth-field">
            <label>Full Name</label>
            <div class="auth-input-wrap">
              <i class="fa-solid fa-user"></i>
              <input type="text" name="name" placeholder="Your full name" required>
            </div>
          </div>
          <div class="auth-field">
            <label>Username</label>
            <div class="auth-input-wrap">
              <i class="fa-solid fa-at"></i>
              <input type="text" name="username" placeholder="Choose a username" required>
            </div>
          </div>
          <div class="auth-field">
            <label>Profile Photo (optional)</label>
            <div class="auth-input-wrap">
              <i class="fa-solid fa-image"></i>
              <input type="file" name="photo" accept="image/*">
            </div>
          </div>
          <div class="auth-field">
            <label>Password</label>
            <div class="auth-input-wrap">
              <i class="fa-solid fa-lock"></i>
              <input type="password" name="password" id="password" placeholder="Create a password" required>
              <i class="fa-solid fa-eye toggle-pw" onclick="togglePw()"></i>
            </div>
          </div>
          <button type="submit" class="auth-btn"><i class="fa-solid fa-user-plus"></i> Create Account</button>
        </form>
        <div class="auth-divider"><span>or</span></div>
        <a href="{% url 'login' %}" class="auth-alt-btn">Already have an account? Sign In</a>
        <a href="{% url 'home' %}" class="auth-back"><i class="fa-solid fa-arrow-left"></i> Back to Shop</a>
      </div>
    </div>
  </div>
  <script>
    function togglePw() {
      const inp = document.getElementById('password');
      inp.type = inp.type === 'password' ? 'text' : 'password';
    }
  </script>
</body>
</html>
REGISTER_EOF
echo "register.html written."

echo "==> Running makemigrations..."
python manage.py makemigrations

echo "==> Running migrate..."
python manage.py migrate

echo ""
echo "✅ Done."
echo "- Register now uses a real 'username' field (no more phone mixup)"
echo "- Product model has brand/cost_price/discount/ram/cpu/screen/gpu/vga/ssd/stock_quantity"
echo "- New StockMovement model for restock tracking"
echo "- register.html rebranded to Angkor PC Shop"
echo "Test: go create a new account at /accounts/register/ and confirm it works."
