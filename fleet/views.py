from django.contrib.auth import login
from .forms import CustomUserCreationForm
import random # To generate a temporary license number for new drivers

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Trip, Driver, Vehicle

@login_required
def dashboard_router(request):
    user = request.user
    
    if user.role == 'Manager':
        # Managers now only see the list of drivers to track their status
        drivers = Driver.objects.all()
        return render(request, 'manager_dashboard.html', {'drivers': drivers})
        
    elif user.role == 'Driver':
        trips = Trip.objects.filter(driver__name=user.username)
        return render(request, 'driver_dashboard.html', {'trips': trips})
        
    elif user.role == 'Passenger':
        trips = Trip.objects.filter(passenger=user)
        return render(request, 'passenger_dashboard.html', {'trips': trips})

@login_required
def book_ride(request):
    """Handles the form submission when a passenger books a ride"""
    if request.method == 'POST' and request.user.role == 'Passenger':
        source = request.POST.get('source')
        destination = request.POST.get('destination')
        weight = request.POST.get('cargo_weight')
        distance = request.POST.get('planned_distance')

        # 1. Find the first available driver
        driver = Driver.objects.filter(status='Available').first()
        
        # 2. Find the first available vehicle that can handle the weight
        vehicle = Vehicle.objects.filter(status='Available', max_load_capacity__gte=weight).first()

        if not driver:
            messages.error(request, "Sorry, no drivers are currently available.")
        elif not vehicle:
            messages.error(request, f"Sorry, no vehicles available that can carry {weight} kg.")
        else:
            # 3. If both are available, create the trip!
            # Inside the book_ride view, update the create block:
            Trip.objects.create(
                passenger=request.user,
                driver=driver,
                vehicle=vehicle,
                source=source,
                destination=destination,
                cargo_weight=weight,
                planned_distance=distance,
                status='Draft' # <-- CHANGE THIS LINE TO 'Draft'
            )
            messages.success(request, "Ride requested! Waiting for driver to accept.")

    return redirect('dashboard')

@login_required
def accept_ride(request, trip_id):
    """Driver accepts the pending request"""
    if request.user.role == 'Driver':
        trip = Trip.objects.get(id=trip_id)
        trip.status = 'Dispatched'
        trip.save() # Because of our models.py rules, this automatically sets Driver/Vehicle to 'On Trip'!
        messages.success(request, "Ride accepted! You are now On Trip.")
    return redirect('dashboard')

@login_required
def complete_ride(request, trip_id):
    """Driver finishes the trip"""
    if request.user.role == 'Driver':
        trip = Trip.objects.get(id=trip_id)
        trip.status = 'Completed'
        trip.save() # This automatically frees up the Driver and Vehicle back to 'Available'
        messages.success(request, "Ride completed successfully!")
    return redirect('dashboard')
def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            # Save the new user to the database
            user = form.save()
            
            # If they registered as a Driver, automatically create their Driver profile!
            if user.role == 'Driver':
                Driver.objects.create(
                    name=user.username,
                    contact_number=user.phone_number,
                    license_number=f"TEMP-{random.randint(1000, 9999)}", # Dummy license for the hackathon
                    license_category="Standard",
                    license_expiry_date="2030-01-01",
                    safety_score=100,
                    status='Available'
                )
                
            # Log them in automatically after successful registration
            login(request, user)
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
        
    return render(request, 'register.html', {'form': form})