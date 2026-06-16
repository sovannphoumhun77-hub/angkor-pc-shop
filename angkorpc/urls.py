from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
from store import views

urlpatterns = [
    path('accounts/', include('accounts.urls')),
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("search-suggestions/", views.search_suggestions, name="search_suggestions"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
