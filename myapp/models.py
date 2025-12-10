from django.db import models

# Create your models here.
class Product(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    file = models.FileField(upload_to='uploads/')

    def __str__(self):
        return self.name

class Orders(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    customer_email = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)
    amount = models.FloatField()
    stripe_checkout_session_id = models.CharField(max_length=255, blank=True, null=True)
    stripe_payment_intent = models.CharField(max_length=255, blank=True, null=True)
    has_paid = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order for {self.product.name} by {self.customer_email}"