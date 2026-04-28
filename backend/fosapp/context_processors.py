from .models import Order, Cart
from django.contrib.auth.models import AnonymousUser

def pending_order_notifications(request):
    if request.user.is_authenticated and request.user.is_superuser:
        pending_count = Order.objects.filter(status='Pending').count()
        pending_orders = Order.objects.filter(status='Pending').order_by('-ordered_on')[:5]  # latest 5
        return {
            'pending_count': pending_count,
            'pending_orders': pending_orders
        }
    return {}


def cart_counts(request):
    if isinstance(request.user, AnonymousUser):
       
        cart_count = 0
    else:
        try:
            reguser = request.user            
            cart_count = Cart.objects.filter(user=reguser).count()
        except:          
            cart_count = 0

    return {
        
        'cart_count': cart_count,
    }