from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.crypto import get_random_string
import uuid


# Create your models here.

class CustomUser(AbstractUser):
    USER ={
        (1,'admin'),
        (2,'regusers'),
        
    }
    user_type = models.CharField(choices=USER,max_length=50,default=1)
    profile_pic = models.ImageField(upload_to='media/profile_pic')
    mobilenumber = models.CharField(max_length=11, unique=True, default='0')


class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class FoodItem(models.Model):
    name = models.CharField(max_length=100)
    FOODTYPE_CHOICES = [
        ('Vegetarian', 'Vegetarian'),
        ('Non-Vegetarian', 'Non-Vegetarian'),
    ]
    foodtype = models.CharField(max_length=20, choices=FOODTYPE_CHOICES, blank=True, default='')
    description = models.TextField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    image = models.ImageField(upload_to='foods/')
    is_available = models.BooleanField(default=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Cart(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    food_item = models.ForeignKey(FoodItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_on = models.DateTimeField(auto_now_add=True)

    def total_price(self):
        return self.quantity * (self.food_item.price + 200)


    def __str__(self):
        return f"{self.food_item.name} in cart of {self.user.username}"



class Order(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Processing', 'Processing'),
        ('Preparing', 'Preparing'),
        ('Ontheway', 'Ontheway'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    )

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(choices=STATUS_CHOICES, max_length=20, default='Pending')
    ordered_on = models.DateTimeField(auto_now_add=True)

    order_number = models.CharField(max_length=20, unique=True, blank=True, null=True)

    billing_address = models.TextField(blank=True)
    delivery_address = models.TextField(blank=True)
    modeofpayment = models.CharField(max_length=250, blank=True)
    transaction_id = models.CharField(max_length=250, blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.order_number:
            last_order = Order.objects.all().order_by('id').last()
            last_id = last_order.id + 1 if last_order else 1
            self.order_number = f"ORD{str(last_id).zfill(6)}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order {self.order_number} by {self.user.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='order_items')
    food_item = models.ForeignKey(FoodItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=8, decimal_places=2)  # price at the time of order

    def get_total(self):
        return self.quantity * (self.price + 200)


    def __str__(self):
        return f"{self.food_item.name} x {self.quantity} in Order {self.order.order_number}"

class Tracking(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='tracking_info',null=True)
    remark = models.CharField(max_length=250,default=0)
    status = models.CharField(max_length=250,default=0)    
    updated_at = models.DateTimeField(auto_now=True)



