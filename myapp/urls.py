from django.urls import path
from myapp import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path("", views.index, name="index"),
path("details/<int:product_id>", views.details, name="details"),
path('success/', views.payment_success_view, name='payment_success'),
path('cancel/', views.payment_cancel_view, name='payment_cancel'),
path('api/checkout_session/<int:id>/', views.create_checkout_session, name='create_checkout_session'),
path('create_new_product/', views.create_new_product, name = "create_new_product"),
path('editproduct/<int:id>/', views.Product_edit, name = "editproduct"),
path('deleteproduct/<int:id>/', views.product_delete, name = "deleteproduct"),
path('dashboard/', views.dashboard, name='dashboard'),
path('register/', views.Register, name='register'),
path('login/', auth_views.LoginView.as_view(template_name = 'myapp/login.html'), name='login'),

  
path('logout/',views.Logout_View, name = 'logout'),
]
