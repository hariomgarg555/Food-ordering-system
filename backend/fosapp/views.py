from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .models import Category, FoodItem, Cart, Order, OrderItem, CustomUser
from django.db.models import Q, Sum

def Index(request):
    return render(request, 'index.html')

def Menu(request):
    categories = Category.objects.all()
    foods = FoodItem.objects.filter(is_available=True).order_by('-created_at')
    ct_list = []
    for cat in categories:
        ct_list.append({'id': cat.id, 'name': cat.name, 'food_count': cat.fooditem_set.filter(is_available=True).count()})
    paginator = Paginator(foods, 6)
    page_number = request.GET.get('page')
    fl = paginator.get_page(page_number)
    foodtypes = foods.values_list('foodtype', flat=True).distinct()
    context = {'fl': fl, 'ct_list': ct_list, 'foodtypes': foodtypes}
    return render(request, 'menu.html', context)

def foodtype_view(request, foodtype):
    categories = Category.objects.all()
    foods = FoodItem.objects.filter(is_available=True, foodtype__icontains=foodtype)
    ct_list = []
    for cat in categories:
        ct_list.append({'id': cat.id, 'name': cat.name, 'food_count': cat.fooditem_set.filter(is_available=True).count()})
    paginator = Paginator(foods, 6)
    page_number = request.GET.get('page')
    fl = paginator.get_page(page_number)
    foodtypes = foods.values_list('foodtype', flat=True).distinct()
    context = {'fl': fl, 'ct_list': ct_list, 'foodtype': foodtype, 'foodtypes': foodtypes}
    return render(request, 'food_by_type.html', context)

def category_foods(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    foods = FoodItem.objects.filter(category=category, is_available=True)
    foodtypes = foods.values_list('foodtype', flat=True).distinct()
    context = {'fl': foods, 'ct_list': [], 'category': category, 'foodtypes': foodtypes}  # ct_list optional
    return render(request, 'category_items.html', context)

def food_detail(request, item_id):
    item = get_object_or_404(FoodItem, id=item_id)
    return render(request, 'food_detail.html', {'item': item})

@login_required
def add_to_cart(request, item_id):
    item = get_object_or_404(FoodItem, id=item_id)
    quantity = int(request.POST.get('quantity', 1))
    cart_item, created = Cart.objects.get_or_create(user=request.user, food_item=item, defaults={'quantity': quantity})
    if not created:
        cart_item.quantity += quantity
        cart_item.save()
    messages.success(request, f'{item.name} added to cart!')
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        cart_count = Cart.objects.filter(user=request.user).aggregate(total=Sum('quantity'))['total'] or 0
        return JsonResponse({'status': 'success', 'cart_count': cart_count})
    return redirect('menu')

@login_required
def cart_view(request):
    cart_items = Cart.objects.filter(user=request.user).select_related('food_item')
    context = {'cart_items': cart_items}
    return render(request, 'cart.html', context)

@login_required
@require_POST
def update_cart(request, item_id):
    item = get_object_or_404(FoodItem, id=item_id)
    cart_item = get_object_or_404(Cart, user=request.user, food_item=item)
    quantity = int(request.POST['quantity'])
    if quantity > 0:
        cart_item.quantity = quantity
        cart_item.save()
        messages.success(request, 'Cart updated!')
    else:
        cart_item.delete()
        messages.success(request, 'Item removed from cart!')
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        cart_count = Cart.objects.filter(user=request.user).aggregate(total=Sum('quantity'))['total'] or 0
        total_amount = cart_items.aggregate(Sum('total_price'))['total_price__sum'] or 0
        return JsonResponse({'status': 'success', 'cart_count': cart_count, 'total': total_amount})
    return redirect('cart')

@login_required
def remove_cart_item(request, item_id):
    item = get_object_or_404(FoodItem, id=item_id)
    cart_item = get_object_or_404(Cart, user=request.user, food_item=item)
    cart_item.delete()
    messages.success(request, 'Item removed!')
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        cart_count = Cart.objects.filter(user=request.user).aggregate(total=Sum('quantity'))['total'] or 0
        return JsonResponse({'status': 'success', 'cart_count': cart_count})
    return redirect('cart')

# Checkout is implemented in this app's views.py
# (the project previously had a placeholder checkout that could cause mismatched totals).


# Add other views as needed: BASE, BASE1, LOGIN etc. based on urls.py
def BASE(request):
    return render(request, 'base.html')

def BASE1(request):
    return render(request, 'base1.html')

# ... more to implement based on urls.py

