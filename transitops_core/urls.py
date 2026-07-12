"""
URL configuration for transitops_core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views # Import Django's built-in auth views
from fleet.views import dashboard_router, book_ride, accept_ride, complete_ride, register # Import register

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Authentication URLs
    path('', auth_views.LoginView.as_view(template_name='login.html'), name='login'), # Make login the homepage
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', register, name='register'),
    
    # Dashboard and Actions
    path('dashboard/', dashboard_router, name='dashboard'),
    path('book-ride/', book_ride, name='book_ride'),
    path('accept-ride/<int:trip_id>/', accept_ride, name='accept_ride'),
    path('complete-ride/<int:trip_id>/', complete_ride, name='complete_ride'),
]