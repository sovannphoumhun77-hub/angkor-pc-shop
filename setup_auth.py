import os

login_html = """{% load static %}
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Login - Angkor PC Shop</title>
  <link rel="stylesheet" href="{% static 'store/style.css' %}">
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">
</head>
<body>
  <div class="auth-wrap">
    <div class="auth-left">
      <div class="auth-brand">
        <h1>អង្គរ កំព្យូទ័រ</h1>
        <p>ANGKOR PC SHOP</p>
        <div class="auth-tagline">Cambodia's trusted computer store</div>
      </div>
      <div class="auth-features">
        <div class="auth-feature"><i class="fa-solid fa-truck-fast"></i><span>Fast Delivery</span></div>
        <div class="auth-feature"><i class="fa-solid fa-shield-halved"></i><span>Genuine Products</span></div>
        <div class="auth-feature"><i class="fa-solid fa-tags"></i><span>Best Prices</span></div>
      </div>
    </div>
    <div class="auth-right">
      <div class="auth-card">
        <div class="auth-card-icon"><i class="fa-solid fa-user-circle"></i></div>
        <h2>Welcome Back</h2>
        <p class="auth-subtitle">Sign in to your account</p>
        {% if messages %}
          {% for msg in messages %}
            <div class="auth-error"><i class="fa-solid fa-circle-exclamation"></i> {{ msg }}</div>
          {% endfor %}
        {% endif %}
        <form method="post">
          {% csrf_token %}
          <div class="auth-field">
            <label>Phone Number</label>
            <div class="auth-input-wrap">
              <i class="fa-solid fa-phone"></i>
              <input type="text" name="phone" placeholder="093 000 000" required>
            </div>
          </div>
          <div class="auth-field">
            <label>Password</label>
            <div class="auth-input-wrap">
              <i class="fa-solid fa-lock"></i>
              <input type="password" name="password" id="password" placeholder="Enter your password" required>
              <i class="fa-solid fa-eye toggle-pw" onclick="togglePw()"></i>
            </div>
          </div>
          <button type="submit" class="auth-btn"><i class="fa-solid fa-right-to-bracket"></i> Sign In</button>
        </form>
        <div class="auth-divider"><span>or</span></div>
        <a href="{% url 'register' %}" class="auth-alt-btn">Create New Account</a>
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
</html>"""

register_html = """{% load static %}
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
        <h1>អង្គរ កំព្យូទ័រ</h1>
        <p>ANGKOR PC SHOP</p>
        <div class="auth-tagline">Cambodia's trusted computer store</div>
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
        <form method="post">
          {% csrf_token %}
          <div class="auth-field">
            <label>Full Name</label>
            <div class="auth-input-wrap">
              <i class="fa-solid fa-user"></i>
              <input type="text" name="name" placeholder="Your full name" required>
            </div>
          </div>
          <div class="auth-field">
            <label>Phone Number</label>
            <div class="auth-input-wrap">
              <i class="fa-solid fa-phone"></i>
              <input type="text" name="phone" placeholder="093 000 000" required>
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
</html>"""

profile_html = """{% load static %}
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Profile - Angkor PC Shop</title>
  <link rel="stylesheet" href="{% static 'store/style.css' %}">
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">
</head>
<body>
  <div class="profile-wrap">
    <div class="profile-header">
      <a href="{% url 'home' %}" class="profile-back"><i class="fa-solid fa-arrow-left"></i> Back to Shop</a>
      <a href="{% url 'logout' %}" class="profile-logout"><i class="fa-solid fa-right-from-bracket"></i> Logout</a>
    </div>
    <div class="profile-body">
      <div class="profile-sidebar">
        <div class="profile-avatar-wrap">
          {% if profile.photo %}
            <img src="{{ profile.photo.url }}" alt="Profile" class="profile-avatar">
          {% else %}
            <div class="profile-avatar-placeholder"><i class="fa-solid fa-user"></i></div>
          {% endif %}
          <div class="profile-avatar-badge"><i class="fa-solid fa-camera"></i></div>
        </div>
        <h3>{{ user.first_name|default:user.username }}</h3>
        <p class="profile-phone"><i class="fa-solid fa-phone"></i> {{ profile.phone }}</p>
        <div class="profile-stats">
          <div><span>0</span><small>Orders</small></div>
          <div><span>0</span><small>Wishlist</small></div>
        </div>
      </div>
      <div class="profile-main">
        <div class="profile-section">
          <h4><i class="fa-solid fa-pen-to-square"></i> Edit Profile</h4>
          {% if messages %}
            {% for msg in messages %}
              <div class="auth-success"><i class="fa-solid fa-circle-check"></i> {{ msg }}</div>
            {% endfor %}
          {% endif %}
          <form method="post" enctype="multipart/form-data">
            {% csrf_token %}
            <div class="auth-field">
              <label>Full Name</label>
              <div class="auth-input-wrap">
                <i class="fa-solid fa-user"></i>
                <input type="text" name="name" value="{{ user.first_name }}" placeholder="Your full name">
              </div>
            </div>
            <div class="auth-field">
              <label>Profile Photo</label>
              <div class="auth-input-wrap file-wrap">
                <i class="fa-solid fa-camera"></i>
                <input type="file" name="photo" accept="image/*" id="photoInput" onchange="previewPhoto(this)">
                <label for="photoInput" class="file-label">Choose Photo</label>
              </div>
            </div>
            <button type="submit" class="auth-btn"><i class="fa-solid fa-floppy-disk"></i> Save Changes</button>
          </form>
        </div>
      </div>
    </div>
  </div>
  <script>
    function previewPhoto(input) {
      if (input.files && input.files[0]) {
        const reader = new FileReader();
        reader.onload = e => {
          const avatar = document.querySelector('.profile-avatar, .profile-avatar-placeholder');
          if (avatar) {
            const img = document.createElement('img');
            img.src = e.target.result;
            img.className = 'profile-avatar';
            avatar.replaceWith(img);
          }
        };
        reader.readAsDataURL(input.files[0]);
      }
    }
  </script>
</body>
</html>"""

auth_css = """
/* ===== AUTH REDESIGN ===== */
.auth-wrap { min-height: 100vh; display: flex; background: #fff; }
.auth-left {
  width: 420px; flex-shrink: 0;
  background: linear-gradient(160deg, var(--primary-dark), var(--primary));
  display: flex; flex-direction: column; justify-content: center;
  padding: 60px 50px; color: #fff;
}
.auth-brand h1 { font-size: 28px; margin: 0 0 4px; color: #fff; }
.auth-brand p { font-size: 13px; letter-spacing: 2px; opacity: 0.8; margin: 0 0 16px; }
.auth-tagline { font-size: 14px; opacity: 0.7; margin-bottom: 50px; line-height: 1.6; }
.auth-features { display: flex; flex-direction: column; gap: 20px; }
.auth-feature { display: flex; align-items: center; gap: 14px; font-size: 14px; opacity: 0.9; }
.auth-feature i {
  width: 38px; height: 38px; background: rgba(255,255,255,0.15);
  border-radius: 10px; display: flex; align-items: center; justify-content: center;
  font-size: 16px; flex-shrink: 0;
}
.auth-right {
  flex: 1; display: flex; align-items: center; justify-content: center;
  padding: 40px 24px; background: #f8fafc;
}
.auth-card {
  background: #fff; border-radius: 20px; padding: 44px 40px;
  width: 100%; max-width: 440px;
  box-shadow: 0 4px 24px rgba(0,0,0,0.07); text-align: center;
}
.auth-card-icon { font-size: 48px; color: var(--primary); margin-bottom: 16px; }
.auth-card h2 { margin: 0 0 6px; font-size: 24px; color: var(--text-dark); }
.auth-subtitle { color: var(--text-muted); font-size: 14px; margin: 0 0 28px; }
.auth-field { text-align: left; margin-bottom: 18px; }
.auth-field label { display: block; font-size: 13px; font-weight: 600; color: var(--text-dark); margin-bottom: 8px; }
.auth-input-wrap {
  display: flex; align-items: center;
  border: 1.5px solid #e5e7eb; border-radius: 10px;
  padding: 12px 14px; transition: 0.2s; background: #fff;
}
.auth-input-wrap:focus-within { border-color: var(--primary); box-shadow: 0 0 0 3px rgba(42,107,209,0.1); }
.auth-input-wrap i { color: var(--text-muted); margin-right: 10px; width: 16px; font-size: 14px; }
.auth-input-wrap input { border: none; background: transparent; flex: 1; outline: none; font-size: 14px; font-family: inherit; color: var(--text-dark); }
.toggle-pw { cursor: pointer; margin-left: 8px; margin-right: 0 !important; }
.auth-btn {
  width: 100%; background: var(--primary); color: #fff; border: none;
  padding: 14px; border-radius: 10px; font-size: 15px; font-weight: 700;
  cursor: pointer; transition: 0.2s; margin-top: 6px; letter-spacing: 0.3px;
}
.auth-btn:hover { background: var(--primary-dark); transform: translateY(-1px); box-shadow: 0 4px 12px rgba(42,107,209,0.3); }
.auth-divider { display: flex; align-items: center; gap: 12px; margin: 20px 0; color: var(--text-muted); font-size: 12px; }
.auth-divider::before, .auth-divider::after { content: ''; flex: 1; height: 1px; background: #e5e7eb; }
.auth-alt-btn {
  display: block; width: 100%; border: 1.5px solid var(--primary); color: var(--primary);
  padding: 13px; border-radius: 10px; font-size: 14px; font-weight: 600;
  cursor: pointer; transition: 0.2s; text-align: center;
}
.auth-alt-btn:hover { background: var(--primary); color: #fff; }
.auth-back { display: inline-block; margin-top: 16px; font-size: 13px; color: var(--text-muted); transition: 0.2s; }
.auth-back:hover { color: var(--primary); }
.auth-error { background: #fef2f2; color: #dc2626; border: 1px solid #fecaca; border-radius: 10px; padding: 12px 16px; font-size: 13px; margin-bottom: 18px; text-align: left; }
.auth-success { background: #f0fdf4; color: #16a34a; border: 1px solid #bbf7d0; border-radius: 10px; padding: 12px 16px; font-size: 13px; margin-bottom: 18px; text-align: left; }
/* ===== PROFILE PAGE ===== */
.profile-wrap { min-height: 100vh; background: #f8fafc; }
.profile-header { display: flex; justify-content: space-between; align-items: center; padding: 16px 32px; background: #fff; border-bottom: 1px solid #eee; }
.profile-back, .profile-logout { font-size: 14px; font-weight: 600; display: flex; align-items: center; gap: 8px; transition: 0.2s; }
.profile-back { color: var(--primary); }
.profile-back:hover { color: var(--primary-dark); }
.profile-logout { color: #dc2626; }
.profile-logout:hover { color: #b91c1c; }
.profile-body { display: flex; gap: 28px; max-width: 960px; margin: 40px auto; padding: 0 24px; align-items: flex-start; }
.profile-sidebar { width: 280px; flex-shrink: 0; background: #fff; border-radius: 20px; padding: 36px 24px; text-align: center; box-shadow: 0 2px 12px rgba(0,0,0,0.06); }
.profile-avatar-wrap { position: relative; display: inline-block; margin-bottom: 16px; }
.profile-avatar { width: 110px; height: 110px; border-radius: 50%; object-fit: cover; border: 4px solid var(--primary); }
.profile-avatar-placeholder { width: 110px; height: 110px; border-radius: 50%; background: var(--bg-light); display: flex; align-items: center; justify-content: center; font-size: 44px; color: var(--primary); border: 4px solid #e5e7eb; }
.profile-avatar-badge { position: absolute; bottom: 4px; right: 4px; background: var(--primary); color: #fff; width: 30px; height: 30px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 13px; border: 2px solid #fff; }
.profile-sidebar h3 { margin: 0 0 4px; font-size: 18px; }
.profile-phone { color: var(--text-muted); font-size: 13px; margin: 0 0 20px; }
.profile-stats { display: flex; gap: 20px; justify-content: center; border-top: 1px solid #eee; padding-top: 18px; }
.profile-stats div { text-align: center; }
.profile-stats span { display: block; font-size: 22px; font-weight: 800; color: var(--primary); }
.profile-stats small { font-size: 11px; color: var(--text-muted); text-transform: uppercase; }
.profile-main { flex: 1; }
.profile-section { background: #fff; border-radius: 20px; padding: 32px; box-shadow: 0 2px 12px rgba(0,0,0,0.06); }
.profile-section h4 { margin: 0 0 24px; font-size: 16px; display: flex; align-items: center; gap: 8px; color: var(--text-dark); border-bottom: 1px solid #eee; padding-bottom: 14px; }
.file-wrap { cursor: pointer; }
.file-wrap input[type="file"] { display: none; }
.file-label { color: var(--primary); font-weight: 600; font-size: 13px; cursor: pointer; }
@media (max-width: 768px) {
  .auth-left { display: none; }
  .profile-body { flex-direction: column; }
  .profile-sidebar { width: 100%; }
}
"""

import re

# Write templates
os.makedirs('store/templates/store', exist_ok=True)
open('store/templates/store/login.html', 'w').write(login_html)
open('store/templates/store/register.html', 'w').write(register_html)
open('store/templates/store/profile.html', 'w').write(profile_html)

# Update CSS - remove old auth section and append new
css = open('store/static/store/style.css').read()
css = re.sub(r'/\* ===== AUTH PAGES =====.*', '', css, flags=re.DOTALL)
css = re.sub(r'/\* ===== AUTH REDESIGN =====.*', '', css, flags=re.DOTALL)
open('store/static/store/style.css', 'w').write(css.rstrip() + '\n' + auth_css)

print("All files written successfully!")
