#!/bin/bash
set -e

# ── 1. Create accounts app ──────────────────────────────────────────────────
python3 manage.py startapp accounts

# ── 2. accounts/forms.py ───────────────────────────────────────────────────
cat > accounts/forms.py << 'EOF'
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
EOF

# ── 3. accounts/views.py ───────────────────────────────────────────────────
cat > accounts/views.py << 'EOF'
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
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
            messages.success(request, f'Welcome, {user.username}! Your account has been created.')
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            next_url = request.POST.get('next') or 'home'
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html', {'next': request.GET.get('next', '')})

def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')

@login_required
def profile_view(request):
    return render(request, 'accounts/profile.html')
EOF

# ── 4. accounts/urls.py ────────────────────────────────────────────────────
cat > accounts/urls.py << 'EOF'
from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/',    views.login_view,    name='login'),
    path('logout/',   views.logout_view,   name='logout'),
    path('profile/',  views.profile_view,  name='profile'),
]
EOF

# ── 5. Templates ───────────────────────────────────────────────────────────
mkdir -p templates/accounts

cat > templates/accounts/register.html << 'EOF'
{% extends 'base.html' %}
{% block title %}Register – Angkor PC Shop{% endblock %}
{% block content %}
<div class="container py-5" style="max-width:480px">
  <h2 class="mb-4 fw-bold">Create Account</h2>
  {% if messages %}
    {% for msg in messages %}
      <div class="alert alert-{{ msg.tags }}">{{ msg }}</div>
    {% endfor %}
  {% endif %}
  <form method="post">
    {% csrf_token %}
    {% for field in form %}
      <div class="mb-3">
        <label class="form-label fw-semibold">{{ field.label }}</label>
        {{ field }}
        {% if field.errors %}
          <div class="text-danger small mt-1">{{ field.errors.0 }}</div>
        {% endif %}
      </div>
    {% endfor %}
    <button type="submit" class="btn btn-primary w-100 mt-2">Register</button>
  </form>
  <p class="text-center mt-3 text-muted">Already have an account? <a href="{% url 'login' %}">Login</a></p>
</div>
{% endblock %}
EOF

cat > templates/accounts/login.html << 'EOF'
{% extends 'base.html' %}
{% block title %}Login – Angkor PC Shop{% endblock %}
{% block content %}
<div class="container py-5" style="max-width:480px">
  <h2 class="mb-4 fw-bold">Login</h2>
  {% if messages %}
    {% for msg in messages %}
      <div class="alert alert-{{ msg.tags }}">{{ msg }}</div>
    {% endfor %}
  {% endif %}
  <form method="post">
    {% csrf_token %}
    <input type="hidden" name="next" value="{{ next }}">
    <div class="mb-3">
      <label class="form-label fw-semibold">Username</label>
      <input type="text" name="username" class="form-control" autofocus required>
    </div>
    <div class="mb-3">
      <label class="form-label fw-semibold">Password</label>
      <input type="password" name="password" class="form-control" required>
    </div>
    <button type="submit" class="btn btn-primary w-100">Login</button>
  </form>
  <p class="text-center mt-3 text-muted">No account? <a href="{% url 'register' %}">Register here</a></p>
</div>
{% endblock %}
EOF

cat > templates/accounts/profile.html << 'EOF'
{% extends 'base.html' %}
{% block title %}My Profile – Angkor PC Shop{% endblock %}
{% block content %}
<div class="container py-5" style="max-width:600px">
  <h2 class="fw-bold mb-4">My Profile</h2>
  <div class="card p-4 shadow-sm">
    <p><strong>Username:</strong> {{ user.username }}</p>
    <p><strong>Email:</strong> {{ user.email }}</p>
    <p><strong>Joined:</strong> {{ user.date_joined|date:"d M Y" }}</p>
    <a href="{% url 'logout' %}" class="btn btn-outline-danger mt-3">Logout</a>
  </div>
</div>
{% endblock %}
EOF

echo "✅ accounts app files created."
echo ""
echo "Next steps — do these manually:"
echo "1. Add 'accounts' to INSTALLED_APPS in settings.py"
echo "2. Add these to settings.py:"
echo "   LOGIN_URL = '/accounts/login/'"
echo "   LOGIN_REDIRECT_URL = '/'"
echo "   LOGOUT_REDIRECT_URL = '/accounts/login/'"
echo "3. Include accounts URLs in your main urls.py:"
echo "   path('accounts/', include('accounts.urls')),"
echo "4. Run: python3 manage.py migrate"
