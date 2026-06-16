from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Q
from .models import Product


def home(request):
    category = request.GET.get("category")
    query = request.GET.get("q", "").strip()

    products = Product.objects.all()

    if category:
        products = products.filter(category__icontains=category)

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(category__icontains=query)
        )

    return render(request, "store/home.html", {
        "products": products,
        "selected_category": category,
        "search_query": query,
    })


def search_suggestions(request):
    query = request.GET.get("q", "").strip()
    suggestions = []
    if len(query) >= 2:
        products = Product.objects.filter(
            Q(name__icontains=query) |
            Q(category__icontains=query)
        ).values("name", "category", "price")[:8]
        suggestions = list(products)
    return JsonResponse({"suggestions": suggestions})
