from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Orders
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
import stripe
import json
from django.http import JsonResponse, HttpResponseNotFound, HttpResponseBadRequest
from .forms import ProductForm, UserRegistrationForm
from django.contrib.auth import logout
from django.contrib import messages

# Create your views here.
def index(request):
    products = Product.objects.all()  # Fetch all products from the database
    context = {
        "products": products 
     } # Pass the products to the template context
    return render(request, 'myapp/index.html', context)


def details(request, product_id):
    product =  Product.objects.get(id=product_id)  # Fetch the product by ID
    stripe_publishable_key = settings.STRIPE_PUBLISHABLE_KEY  # Get the Stripe publishable key from settings
   
    return render(request, 'myapp/details.html', {"product": product,'stripe_publishable_key': stripe_publishable_key})  # Render the details template


@csrf_exempt
def create_checkout_session(request, id):
    request_data = json.loads(request.body.decode('utf-8'))  # Parse the JSON request body
    email = request_data.get('email').strip()  # Get the email from the request data and strip any whitespace
    if not email:
        return HttpResponseBadRequest("Email is required")
    product = Product.objects.get(id = id)
    stripe.api_key = settings.STRIPE_SECRET_KEY
    checkout_session = stripe.checkout.Session.create(
        customer_email = email,  # Get the email from the request data
        payment_method_types = ['card'],  # Specify the payment method types
        line_items = [
            {
                'price_data':{
                    'currency': 'usd',  # Set the currency
                    'product_data':{
                        'name': product.name,  # Set the product name
                    },
                    'unit_amount' : int(product.price * 100)  # Set the product price in cents

                },
                'quantity': 1,
            }
        ],
        mode = 'payment',  # Set the mode to payment
        success_url = request.build_absolute_uri('/success/')+ "?session_id={CHECKOUT_SESSION_ID}",  # Set the success URL
        cancel_url = request.build_absolute_uri('/cancel/')  # Set the cancel URL
    )
    order = Orders()
    order.customer_email = request_data['email']
    order.product = product
    order.amount = float(product.price)
    order.stripe_checkout_session_id = checkout_session.id
    
    print("Session ID:", checkout_session.id)
    print("Payment Intent:", checkout_session.payment_intent)
    order.save()
    return JsonResponse({
        'sessionId': checkout_session.id  # Return the session ID in the response
    })


def payment_success_view(request):
    session_id = request.GET.get('session_id')  # Get the session ID from the query parameters
    if session_id is None:
        return HttpResponseNotFound("Session ID not found")
    stripe.api_key = settings.STRIPE_SECRET_KEY
    session = stripe.checkout.Session.retrieve(session_id)  # Retrieve the session from Stripe
    order = get_object_or_404(Orders, stripe_checkout_session_id= session_id ) # Get the order associated with the session

    order.has_paid = True  # Mark the order as paid
    order.save()  # Save the updated order
    return render(request, 'myapp/success.html', {'order': order})  # Render the success template with the order details

def payment_cancel_view(request):
    return render(request, 'myapp/cancel.html')  # Render the cancel template


def create_new_product(request):
    if request.method == "POST":
        product_form = ProductForm(request.POST, request.FILES)
        if product_form.is_valid():
            product_form.save()
            return redirect('index')
    else:
        product_form = ProductForm()

    return render(request, 'myapp/AddProduct.html', {'product_form': product_form})

def Product_edit(request, id):
    product = Product.objects.get(id = id)
    product_form = ProductForm(request.POST or None , request.FILES or None, instance= product)
    if request.method == "POST":
        if product_form.is_valid():
            product_form.save()
            return redirect('index')

    return render(request, 'myapp/editProduct.html', {'product_form': product_form, 'product': product})

def product_delete(request, id):
    product = Product.objects.get(id = id )
    if request.method == "POST":
        product.delete()
        return redirect('index')

    return render(request, 'myapp/delete_product.html', {'product': product})

def dashboard(request):
    products = Product.objects.all()  # Fetch all products from the database
    context = {
        "products": products 
     } # Pass the products to the template context
    return render(request, 'myapp/dashboard.html', context)

def Register(request):
    if request.method == "POST":
        user_form = UserRegistrationForm(request.POST)
        if user_form.is_valid():
            new_user = user_form.save(commit=False)
            new_user.set_password(user_form.cleaned_data['password'])
            new_user.save()
        return redirect('index')
    else:

        user_form = UserRegistrationForm()

    return render(request, 'myapp/Register.html', {'user_form': user_form})  # Render the register template

def Logout_View(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')