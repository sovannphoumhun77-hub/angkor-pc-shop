from django.db import models
from django.contrib.auth.models import User


class Product(models.Model):
    name = models.CharField(max_length=200)
    brand = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    cost_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=5, decimal_places=2, default=0)  # percent
    image = models.ImageField(upload_to="products/", max_length=500)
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
    message = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    is_staff_reply = models.BooleanField(default=False)
    image = models.ImageField(upload_to='chat_images/', blank=True, null=True, max_length=500)
    audio = models.FileField(
        upload_to='chat_audio/',
        blank=True,
        null=True,
        storage=None if False else __import__('cloudinary_storage.storage', fromlist=['VideoMediaCloudinaryStorage']).VideoMediaCloudinaryStorage()
    )
    deleted_by_sender = models.BooleanField(default=False)
    deleted_by_receiver = models.BooleanField(default=False)
    deleted_for_everyone = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.sender.username}: {self.message[:30]}"
