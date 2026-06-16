from django.urls import path
from . import views

urlpatterns = [
    path('register/',    views.register_view,  name='register'),
    path('login/',       views.login_view,     name='login'),
    path('logout/',      views.logout_view,    name='logout'),
    path('profile/',     views.profile_view,   name='profile'),
    path('dashboard/',   views.user_dashboard, name='user_dashboard'),
    path('staff/',       views.staff_dashboard, name='staff_dashboard'),
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
]
