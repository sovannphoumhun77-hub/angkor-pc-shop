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
    path('admin-panel/product/<int:pk>/edit/', views.admin_edit_product, name='admin_edit_product'),
    path('admin/analytics/', views.admin_analytics, name='admin_analytics'),
    path('admin/authentication/', views.admin_authentication, name='admin_authentication'),
    path('admin/calendar/', views.admin_calendar, name='admin_calendar'),
    path('admin/crm/', views.admin_crm, name='admin_crm'),
    path('add-product/', views.add_product_view, name='add_product'),
    path('admin/staff/create/', views.admin_staff_create, name='admin_staff_create'),
    path('admin/staff/<int:pk>/delete/', views.admin_staff_delete, name='admin_staff_delete'),
    path('admin/crm/<int:pk>/edit/', views.admin_customer_edit, name='admin_customer_edit'),
    path('admin/crm/<int:pk>/delete/', views.admin_customer_delete, name='admin_customer_delete'),
    path('admin/invoice/', views.admin_invoice, name='admin_invoice'),
    path('admin/roles/', views.admin_roles, name='admin_roles'),
]
