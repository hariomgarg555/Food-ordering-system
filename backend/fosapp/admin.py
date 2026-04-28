from django.contrib import admin
from .models import CustomUser, Category, FoodItem, Cart, Order, OrderItem, Tracking

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'user_type', 'mobilenumber', 'date_joined']
    list_filter = ['user_type', 'is_staff', 'is_active']
    search_fields = ['username', 'email', 'mobilenumber']

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at', 'updated_at']
    search_fields = ['name']

@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'is_available', 'created_at']
    list_filter = ['category', 'is_available', 'foodtype']
    search_fields = ['name', 'description']

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'user', 'total_amount', 'status', 'ordered_on']
    list_filter = ['status', 'ordered_on']
    search_fields = ['order_number', 'user__username']
    inlines = [OrderItemInline]
    readonly_fields = ['order_number']

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'food_item', 'quantity', 'added_on']
    list_filter = ['added_on']
    search_fields = ['user__username', 'food_item__name']

@admin.register(Tracking)
class TrackingAdmin(admin.ModelAdmin):
    list_display = ['order', 'status', 'remark', 'updated_at']
    list_filter = ['status', 'updated_at']
    search_fields = ['order__order_number', 'remark']

admin.site.site_header = "Food Ordering Admin"
admin.site.site_title = "FOS Admin"
admin.site.index_title = "Welcome to Food Ordering System"

