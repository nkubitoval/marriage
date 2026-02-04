from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from decimal import Decimal


class RentLocation(models.Model):
    """Model for rental locations (venues)"""
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True, null=True)
    address = models.CharField(max_length=500)
    city = models.CharField(max_length=100)
    capacity = models.IntegerField(validators=[MinValueValidator(1)], help_text="Maximum capacity")
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    amenities = models.TextField(blank=True, null=True, help_text="List amenities separated by commas")
    image_url = models.URLField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = "Rent Locations"

    def __str__(self):
        return f"{self.name} - {self.city}"


class RentCar(models.Model):
    """Model for rental cars"""
    TRANSMISSION_CHOICES = [
        ('automatic', 'Automatic'),
        ('manual', 'Manual'),
    ]
    
    FUEL_CHOICES = [
        ('petrol', 'Petrol'),
        ('diesel', 'Diesel'),
        ('hybrid', 'Hybrid'),
        ('electric', 'Electric'),
    ]

    brand = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    year = models.IntegerField()
    plate_number = models.CharField(max_length=20, unique=True)
    color = models.CharField(max_length=50)
    transmission = models.CharField(max_length=10, choices=TRANSMISSION_CHOICES)
    fuel_type = models.CharField(max_length=20, choices=FUEL_CHOICES)
    seats = models.IntegerField(validators=[MinValueValidator(1)])
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    mileage = models.IntegerField(blank=True, null=True, help_text="Current mileage in km")
    image_url = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ['brand', 'model']
        verbose_name_plural = "Rent Cars"
        unique_together = ['brand', 'model', 'plate_number']

    def __str__(self):
        return f"{self.year} {self.brand} {self.model} ({self.plate_number})"


class Budget(models.Model):
    """Model for tracking budgets"""
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    total_budget = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def total_spent(self):
        """Calculate total spent from all budget items"""
        return sum((item.total_price for item in self.items.all()), Decimal('0'))

    @property
    def remaining_budget(self):
        """Calculate remaining budget"""
        return self.total_budget - self.total_spent

    @property
    def percentage_spent(self):
        """Calculate percentage of budget spent"""
        if self.total_budget == 0:
            return 0
        return round((self.total_spent / self.total_budget) * 100, 2)


class BudgetItem(models.Model):
    """Model for individual budget items"""
    budget = models.ForeignKey(Budget, on_delete=models.CASCADE, related_name='items')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    quantity = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    category = models.CharField(
        max_length=100,
        choices=[
            ('venue', 'Venue'),
            ('catering', 'Catering'),
            ('decoration', 'Decoration'),
            ('transportation', 'Transportation'),
            ('photography', 'Photography'),
            ('music', 'Music/DJ'),
            ('attire', 'Attire'),
            ('flowers', 'Flowers'),
            ('invitation', 'Invitation'),
            ('other', 'Other'),
        ],
        default='other'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['category', 'name']

    def __str__(self):
        return f"{self.name} - {self.budget.title}"

    @property
    def total_price(self):
        """Calculate total price for this item"""
        return self.quantity * self.unit_price
