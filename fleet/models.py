from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    # These are the three different logins/roles
    ROLE_CHOICES = [
        ('Manager', 'Manager'),
        ('Driver', 'Driver'),
        ('Passenger', 'Passenger'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='Passenger')
    phone_number = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.role})"


from django.db import models

class Vehicle(models.Model):
    STATUS_CHOICES = [
        ('Available', 'Available'),
        ('On Trip', 'On Trip'),
        ('In Shop', 'In Shop'),
        ('Retired', 'Retired'),
    ]

    # Requirement: Registration Number must be unique
    registration_number = models.CharField(max_length=50, unique=True) 
    name_model = models.CharField(max_length=100)
    vehicle_type = models.CharField(max_length=50)
    max_load_capacity = models.DecimalField(max_digits=10, decimal_places=2, help_text="In kg")
    odometer = models.DecimalField(max_digits=10, decimal_places=2)
    acquisition_cost = models.DecimalField(max_digits=15, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Available')

    def __str__(self):
        return f"{self.registration_number} - {self.name_model}"

class Driver(models.Model):
    STATUS_CHOICES = [
        ('Available', 'Available'),
        ('On Trip', 'On Trip'),
        ('Off Duty', 'Off Duty'),
        ('Suspended', 'Suspended'),
    ]

    name = models.CharField(max_length=100)
    license_number = models.CharField(max_length=50, unique=True)
    license_category = models.CharField(max_length=20)
    license_expiry_date = models.DateField()
    contact_number = models.CharField(max_length=15)
    safety_score = models.IntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Available')

    current_location = models.CharField(max_length=200, default="Dispatch Center")
    distance_from_passenger = models.CharField(max_length=50, default="Calculating...")

    def get_active_trip(self):
        # This searches for any trip this driver is on that is currently active
        return self.trip_set.filter(status='Dispatched').first()

    def __str__(self):
        return self.name


from django.core.exceptions import ValidationError

class Trip(models.Model):
    passenger = models.ForeignKey(User, on_delete=models.CASCADE, related_name='trips_as_passenger', null=True)
    LIFECYCLE_CHOICES = [
        ('Draft', 'Draft'),
        ('Dispatched', 'Dispatched'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    ]

    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE)
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE)
    source = models.CharField(max_length=200)
    destination = models.CharField(max_length=200)
    cargo_weight = models.DecimalField(max_digits=10, decimal_places=2)
    planned_distance = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=LIFECYCLE_CHOICES, default='Draft')

    def clean(self):
        # Rule: Cargo Weight must not exceed vehicle's max capacity
        if self.cargo_weight > self.vehicle.max_load_capacity:
            raise ValidationError(f"Cargo weight exceeds vehicle max capacity of {self.vehicle.max_load_capacity} kg.")
        
        # Rule: Drivers with Suspended status cannot be assigned
        if self.driver.status == 'Suspended':
            raise ValidationError("Cannot assign a suspended driver.")
            
        # Rule: Retired or In Shop vehicles must never appear in dispatch
        if self.vehicle.status in ['Retired', 'In Shop']:
            raise ValidationError("Vehicle is not available for dispatch.")

    def save(self, *args, **kwargs):
        # Rule: Dispatching automatically changes vehicle/driver status
        if self.status == 'Dispatched':
            self.vehicle.status = 'On Trip'
            self.driver.status = 'On Trip'
            self.vehicle.save()
            self.driver.save()
            
        # Rule: Completing a trip sets them back to Available
        elif self.status in ['Completed', 'Cancelled']:
            self.vehicle.status = 'Available'
            self.driver.status = 'Available'
            self.vehicle.save()
            self.driver.save()
            
        super().save(*args, **kwargs)