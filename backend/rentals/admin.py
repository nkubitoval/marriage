from django.contrib import admin
from django.utils.html import format_html
from .models import RentLocation, RentCar, Budget, BudgetItem


@admin.register(RentLocation)
class RentLocationAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'capacity', 'price_per_day', 'is_available', 'created_at')
    list_filter = ('city', 'is_available', 'created_at')
    search_fields = ('name', 'city', 'address')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'is_available')
        }),
        ('Location Details', {
            'fields': ('address', 'city', 'capacity')
        }),
        ('Pricing & Contact', {
            'fields': ('price_per_day', 'phone', 'email')
        }),
        ('Amenities & Media', {
            'fields': ('amenities', 'image_url')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(RentCar)
class RentCarAdmin(admin.ModelAdmin):
    list_display = ('plate_number', 'get_car_name', 'year', 'seats', 'price_per_day', 'is_available')
    list_filter = ('brand', 'transmission', 'fuel_type', 'is_available', 'year')
    search_fields = ('brand', 'model', 'plate_number')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Vehicle Information', {
            'fields': ('brand', 'model', 'year', 'color', 'plate_number')
        }),
        ('Specifications', {
            'fields': ('transmission', 'fuel_type', 'seats', 'mileage')
        }),
        ('Rental Details', {
            'fields': ('price_per_day', 'is_available')
        }),
        ('Media', {
            'fields': ('image_url',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_car_name(self, obj):
        return f"{obj.brand} {obj.model}"
    get_car_name.short_description = "Car"


class BudgetItemInline(admin.TabularInline):
    model = BudgetItem
    extra = 1
    fields = ('name', 'category', 'quantity', 'unit_price', 'total_price')
    readonly_fields = ('total_price', 'created_at')


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ('title', 'total_budget', 'get_total_spent', 'get_remaining', 'percentage_spent', 'is_active')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title', 'description')
    readonly_fields = ('created_at', 'updated_at', 'get_summary')
    inlines = [BudgetItemInline]
    
    fieldsets = (
        ('Budget Information', {
            'fields': ('title', 'description', 'total_budget', 'is_active')
        }),
        ('Summary', {
            'fields': ('get_summary',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_total_spent(self, obj):
        return f"${obj.total_spent:.2f}"
    get_total_spent.short_description = "Total Spent"
    
    def get_remaining(self, obj):
        remaining = obj.remaining_budget
        color = 'green' if remaining >= 0 else 'red'
        formatted = f"{remaining:.2f}"
        return format_html("<span style='color: {}'>${}</span>", color, formatted)
    get_remaining.short_description = "Remaining"
    
    def get_summary(self, obj):
        return format_html(
            "<div style=\"background-color: #f0f0f0; padding: 15px; border-radius: 5px;\">"
            "<p><strong>Total Budget:</strong> ${:.2f}</p>"
            "<p><strong>Total Spent:</strong> ${:.2f}</p>"
            "<p><strong>Remaining:</strong> ${:.2f}</p>"
            "<p><strong>Percentage Used:</strong> {}%</p>"
            "</div>",
            obj.total_budget, obj.total_spent, obj.remaining_budget, obj.percentage_spent
        )
    get_summary.short_description = "Budget Summary"


@admin.register(BudgetItem)
class BudgetItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'budget', 'category', 'quantity', 'unit_price', 'get_total')
    list_filter = ('category', 'budget', 'created_at')
    search_fields = ('name', 'budget__title')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Item Details', {
            'fields': ('budget', 'name', 'description', 'category')
        }),
        ('Pricing', {
            'fields': ('quantity', 'unit_price')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_total(self, obj):
        return f"${obj.total_price:.2f}"
    get_total.short_description = "Total Price"
