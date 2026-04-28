from django.shortcuts import render,redirect,HttpResponse
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from fosapp.models import CustomUser, Category, FoodItem, Order, Tracking
from django.contrib.auth import get_user_model
from django.http import JsonResponse
import logging
import random
from django.shortcuts import get_object_or_404
from datetime import datetime
from django.db.models import Q
from django.contrib.auth.hashers import make_password
from django.utils.dateparse import parse_date
from django.db.models import Sum
from django.db.models import Sum, F, FloatField
User = get_user_model()


login_required(login_url='/')
def Add_Category(request):
    if request.method == "POST":
        catname = request.POST.get('catname')
        desc = request.POST.get('desc')

        cate = Category(name = catname,
        description = desc
        )
        cate.save()
        messages.success(request,'Category Details Added Succeesfully!!!')
        return redirect("add_category")
    return render(request,'admin/add-category.html')



login_required(login_url='/')
def Manage_Category(request):
    ct_list = Category.objects.all()  # Fetch all Courier Office
    
    # Pagination logic
    paginator = Paginator(ct_list, 10)  # 5 Courier Office per page
    page_number = request.GET.get('page')  # Get the page number from request
    ct = paginator.get_page(page_number)  # Get the current page
    
    context = {'ct': ct}  # Pass paginated data
    return render(request, 'admin/manage_category.html', context)


login_required(login_url='/')
def Delete_Category(request,id):
    ct = Category.objects.get(id=id)
    ct.delete()
    messages.success(request,'Record Delete Succeesfully!!!')
    
    return redirect('manage_category')

@login_required(login_url='/')
def Update_Category(request, id):
    category = get_object_or_404(Category, id=id)
    
    context = {
        'cl': category,
    }

    return render(request, 'admin/update_category.html', context)


@login_required(login_url='/')
def Update_Category_Details(request):
    if request.method == 'POST':
        cat_id = request.POST.get('cat_id')
        catname = request.POST.get('catname')
        desc = request.POST.get('desc')
        cat = Category.objects.get(id=cat_id)
        cat.name = catname
        cat.description = desc
        cat.save()
        messages.success(request,"Your category detail has been updated successfully")
        return redirect('manage_category')

    return render(request, 'admin/update_category.html')



login_required(login_url='/')
def Add_Food_Item(request):
    ct_list = Category.objects.all()
    if request.method == "POST":        
        catid = request.POST.get('cat_id')
        foodname = request.POST.get('foodname')
        foodtype = request.POST.get('foodtype')
        fooddesc = request.POST.get('fooddesc')
        foodprice = request.POST.get('foodprice')
        foodimage = request.FILES.get('foodimage')
        category_instance = Category.objects.get(id=catid)

        fooditems = FoodItem(name = foodname,
        description = fooddesc,
        foodtype=foodtype,
        price = foodprice,
        image = foodimage,
        category = category_instance
        )
        fooditems.save()
        messages.success(request,'Food items Details Added Succeesfully!!!')
        return redirect("add_food_item")
    context = {'ct': ct_list}    
    return render(request,'admin/add-food-items.html',context)



login_required(login_url='/')
def Manage_Food_Item(request):
    food_list = FoodItem.objects.all()  # Fetch all food Items
    
    # Pagination logic
    paginator = Paginator(food_list, 10)  # 10 Courier Office per page
    page_number = request.GET.get('page')  # Get the page number from request
    fl = paginator.get_page(page_number)  # Get the current page
    
    context = {'fl': fl}  # Pass paginated data
    return render(request, 'admin/manage_fooditems.html', context)


login_required(login_url='/')
def Delete_Food_Item(request,id):
    fi = FoodItem.objects.get(id=id)
    fi.delete()
    messages.success(request,'Record Delete Succeesfully!!!')    
    return redirect('manage_food_item')


@login_required(login_url='/')
def Update_Food_Item(request, id):
    ct_list = Category.objects.all()
    fitems = get_object_or_404(FoodItem, id=id)
    
    context = {
        'fitems': fitems,
        'ct': ct_list,
    }

    return render(request, 'admin/update_fooditems.html', context)


@login_required(login_url='/')
def Update_Food_Item_Details(request):
    if request.method == 'POST':
        food_id = request.POST.get('fid')
        foodname = request.POST.get('foodname')
        foodtype = request.POST.get('foodtype')
        fooddesc = request.POST.get('fooddesc')
        foodprice = request.POST.get('foodprice')
        foodimage = request.FILES.get('foodimage')
        food_instance = FoodItem.objects.get(id=food_id)
        food_instance.name = foodname
        food_instance.description = fooddesc
        food_instance.foodtype = foodtype
        food_instance.price = foodprice
        if foodimage !=None and foodimage != "":
               food_instance.image = foodimage
        food_instance.save()
        messages.success(request,"Your food items has been updated successfully")
        return redirect('manage_food_item')

    return render(request, 'admin/update_fooditems.html')

@login_required(login_url='/')
def Registered_Users(request):
    regusers_list = CustomUser.objects.filter(user_type='2')
    page = request.GET.get('page', 1)

    paginator = Paginator(regusers_list, 10)  # Show 10 regusers per page

    try:
        regusers = paginator.page(page)
    except PageNotAnInteger:
        regusers = paginator.page(1)
    except EmptyPage:
        regusers = paginator.page(paginator.num_pages)

    context = {'regusers': regusers}
    return render(request, 'admin/reguser.html', context)


@login_required(login_url='/')
def User_food_order(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    orders = Order.objects.filter(user=user).order_by('-ordered_on')
    return render(request, 'admin/user_food_order.html', {
        'orders': orders,
        'target_user': user,  # Renamed to avoid confusion with request.user
        'is_admin_view': True  # Add this flag for template
    })



login_required(login_url='/')
def DELETE_REGUSERS(request,id):
    regusers = CustomUser.objects.get(id=id)
    regusers.delete()
    messages.success(request,'Record Delete Succeesfully!!!')    
    return redirect('registered_users')



@login_required(login_url='/')
def NEWORDER(request):
    # Fetch orders with related order items and food items
    orders = Order.objects.filter(status='Pending')\
                .prefetch_related('order_items__food_item')\
                .order_by('-ordered_on')

    # Paginate the orders
    page = request.GET.get('page', 1)
    paginator = Paginator(orders, 10)

    try:
        paginated_orders = paginator.page(page)
    except PageNotAnInteger:
        paginated_orders = paginator.page(1)
    except EmptyPage:
        paginated_orders = paginator.page(paginator.num_pages)

    context = {
        'paginated_orders': paginated_orders,
    }

    return render(request, 'admin/order-list.html', context)

@login_required(login_url='/login')
def view_order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order_items = order.order_items.all()
    total_price = sum([item.get_total() for item in order_items])
    tracking_history = Tracking.objects.filter(order=order).order_by('updated_at')

    # Check if order is still in an updatable state
    has_pending_items = order.status in ['Pending', 'Processing', 'Preparing','Ontheway']

    context = {
        'order': order,
        'order_items': order_items,
        'total_price': total_price,
        'has_pending_items': has_pending_items,
        'tracking_history': tracking_history,
    }
    return render(request, 'admin/view_order_details.html', context)



@login_required(login_url='/')
def update_order(request, id):
    order = get_object_or_404(Order, id=id)

    if request.method == 'POST':
        remark = request.POST.get('remark')
        status = request.POST.get('status')

        # ✅ Update Order status only if still updatable
        if order.status in ['Pending', 'Processing', 'Preparing','Ontheway']:
            order.status = status
            order.save()

            # ✅ Create a new Tracking record
            Tracking.objects.create(
                order=order,
                remark=remark,
                status=status
            )

            messages.success(request, "Order status updated successfully.")
        else:
            messages.warning(request, "This order is already finalized and cannot be updated.")

        return redirect('view_order_detail', order_id=id)

    # GET request – show order and its tracking history
    tracking_history = Tracking.objects.filter(order=order).order_by('updated_at')

    context = {
        'order': order,
        'tracking_history': tracking_history,
        
    }
    return render(request, 'admin/view_order_details.html', context)


@login_required(login_url='/')
def PROCESSINGORDER(request):
    # Fetch orders with related order items and food items
    orders = Order.objects.filter(status='Processing')\
                .prefetch_related('order_items__food_item')\
                .order_by('-ordered_on')

    # Paginate the orders
    page = request.GET.get('page', 1)
    paginator = Paginator(orders, 10)

    try:
        paginated_orders = paginator.page(page)
    except PageNotAnInteger:
        paginated_orders = paginator.page(1)
    except EmptyPage:
        paginated_orders = paginator.page(paginator.num_pages)

    context = {
        'paginated_orders': paginated_orders,
    }

    return render(request, 'admin/order-list.html', context)


@login_required(login_url='/')
def PREPARINGORDER(request):
    # Fetch orders with related order items and food items
    orders = Order.objects.filter(status='Preparing')\
                .prefetch_related('order_items__food_item')\
                .order_by('-ordered_on')

    # Paginate the orders
    page = request.GET.get('page', 1)
    paginator = Paginator(orders, 10)

    try:
        paginated_orders = paginator.page(page)
    except PageNotAnInteger:
        paginated_orders = paginator.page(1)
    except EmptyPage:
        paginated_orders = paginator.page(paginator.num_pages)

    context = {
        'paginated_orders': paginated_orders,
    }

    return render(request, 'admin/order-list.html', context)
@login_required(login_url='/')
def OTWORDER(request):
    # Fetch orders with related order items and food items
    orders = Order.objects.filter(status='Ontheway')\
                .prefetch_related('order_items__food_item')\
                .order_by('-ordered_on')

    # Paginate the orders
    page = request.GET.get('page', 1)
    paginator = Paginator(orders, 10)

    try:
        paginated_orders = paginator.page(page)
    except PageNotAnInteger:
        paginated_orders = paginator.page(1)
    except EmptyPage:
        paginated_orders = paginator.page(paginator.num_pages)

    context = {
        'paginated_orders': paginated_orders,
    }

    return render(request, 'admin/order-list.html', context)

@login_required(login_url='/')
def DELIVEREDORDER(request):
    # Fetch orders with related order items and food items
    orders = Order.objects.filter(status='Delivered')\
                .prefetch_related('order_items__food_item')\
                .order_by('-ordered_on')

    # Paginate the orders
    page = request.GET.get('page', 1)
    paginator = Paginator(orders, 10)

    try:
        paginated_orders = paginator.page(page)
    except PageNotAnInteger:
        paginated_orders = paginator.page(1)
    except EmptyPage:
        paginated_orders = paginator.page(paginator.num_pages)

    context = {
        'paginated_orders': paginated_orders,
    }

    return render(request, 'admin/order-list.html', context)


@login_required(login_url='/')
def CANCELLEDORDER(request):
    # Fetch orders with related order items and food items
    orders = Order.objects.filter(status='Cancelled')\
                .prefetch_related('order_items__food_item')\
                .order_by('-ordered_on')

    # Paginate the orders
    page = request.GET.get('page', 1)
    paginator = Paginator(orders, 10)

    try:
        paginated_orders = paginator.page(page)
    except PageNotAnInteger:
        paginated_orders = paginator.page(1)
    except EmptyPage:
        paginated_orders = paginator.page(paginator.num_pages)

    context = {
        'paginated_orders': paginated_orders,
    }

    return render(request, 'admin/order-list.html', context)


@login_required(login_url='/')
def ALLORDER(request):
    # Fetch orders with related order items and food items
    orders = Order.objects.all().prefetch_related('order_items__food_item').order_by('-ordered_on')

    # Paginate the orders
    page = request.GET.get('page', 1)
    paginator = Paginator(orders, 10)

    try:
        paginated_orders = paginator.page(page)
    except PageNotAnInteger:
        paginated_orders = paginator.page(1)
    except EmptyPage:
        paginated_orders = paginator.page(paginator.num_pages)

    context = {
        'paginated_orders': paginated_orders,
    }

    return render(request, 'admin/order-list.html', context)



@login_required(login_url='/')
def Between_Date_Order_Report(request):
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    orders = []

    if start_date and end_date:
        # Validate the date inputs
        try:
            start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
        except ValueError:
            return render(request, 'admin/betdates-order-report.html', {'orders': orders, 'error_message': 'Invalid date format'})

        # Filter orders between the given date range
        orders = Order.objects.filter(ordered_on__range=(start_date, end_date))

    return render(request, 'admin/betdates-order-report.html', {'orders': orders, 'start_date': start_date, 'end_date': end_date})






@login_required(login_url='/')
def sales_report(request):
    if request.method == 'POST':
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')

        start_date = parse_date(start_date)
        end_date = parse_date(end_date)

        if start_date and end_date:
            orders = Order.objects.filter(
                ordered_on__date__gte=start_date,
                ordered_on__date__lte=end_date,
                status='Delivered'
            ).distinct()

            order_data = []
            for order in orders:
                items = order.order_items.all()

                total_quantity = items.aggregate(total_qty=Sum('quantity'))['total_qty'] or 0
                total_price = items.aggregate(
                    total_price=Sum(F('quantity') * F('price'), output_field=FloatField())
                )['total_price'] or 0.0

                order_data.append({
                    'order': order,
                    'total_quantity': total_quantity,
                    'total_price': total_price,
                })

            overall_quantity = sum(data['total_quantity'] for data in order_data)
            overall_price = sum(data['total_price'] for data in order_data)

            return render(request, 'admin/sales_report.html', {
                'order_data': order_data,
                'overall_quantity': overall_quantity,
                'overall_price': overall_price,
                'start_date': start_date,
                'end_date': end_date
            })
        else:
            messages.error(request, "Please provide both start and end dates.")

    return render(request, 'admin/sales_report.html')


@login_required(login_url='/')
def Search_Order(request):
    if request.method == "GET":
        query = request.GET.get('query', '')
        if query:
            orders = Order.objects.filter(
                Q(order_number__icontains=query) |
                Q(user__first_name__icontains=query) |
                Q(user__last_name__icontains=query)
            ).distinct()

            if orders.exists():
                messages.success(request, f"Results for: '{query}'")
            else:
                messages.warning(request, f"No results found for: '{query}'")

            return render(request, 'admin/search_order.html', {'orders': orders, 'query': query})
        else:
            messages.info(request, "Please enter a search term.")
            return render(request, 'admin/search_order.html')
