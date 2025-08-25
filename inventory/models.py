# inventory/models.py
from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
import datetime
from nepali_datetime import date as NepaliDate

def validate_nepali_date(value):
    """Validate and convert Nepali date (YYYY-MM-DD BS) to Gregorian."""
    try:
        if isinstance(value, str):
            # Expect BS date in YYYY-MM-DD format
            nepali_date = NepaliDate.from_date_string(value, fmt="%Y-%m-%d")
            return nepali_date.to_datetime_date()
        elif isinstance(value, datetime.date):
            return value
        raise ValidationError("Invalid Nepali date format. Use YYYY-MM-DD (BS).")
    except Exception as e:
        raise ValidationError(f"Invalid date: {str(e)}")

class PC(models.Model):
    serial_number = models.CharField(max_length=50, unique=True)
    date = models.DateField(validators=[validate_nepali_date])
    branch = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    ip_address = models.CharField(max_length=15, unique=True)
    hostname = models.CharField(max_length=100)
    remarks = models.TextField(blank=True)
    out_date = models.DateField(null=True, blank=True, validators=[validate_nepali_date])
    brand = models.CharField(max_length=50)
    org_sys_install_date = models.DateField(null=True, blank=True, validators=[validate_nepali_date])
    bios_version = models.CharField(max_length=50)
    ram = models.CharField(max_length=50)
    hdd = models.CharField(max_length=50)
    ssd = models.CharField(max_length=50, blank=True)
    os_version = models.CharField(max_length=50)
    processor = models.CharField(max_length=100)
    model_no = models.CharField(max_length=50)
    domain_user = models.CharField(max_length=100, blank=True, null=True)
    setup_by = models.CharField(max_length=100)
    setup_complete = models.BooleanField(default=False)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.serial_number} - {self.hostname}"

    def clean(self):
        """Ensure uniqueness and validate fields."""
        super().clean()
        if PC.objects.filter(serial_number=self.serial_number).exclude(pk=self.pk).exists():
            raise ValidationError("Serial number must be unique.")
        if PC.objects.filter(ip_address=self.ip_address).exclude(pk=self.pk).exists():
            raise ValidationError("IP address must be unique.")
        
    


class PCLog(models.Model):
    ACTION_CHOICES = [
        ('ADD', 'Add'),
        ('EDIT', 'Edit'),
        ('DELETE', 'Delete'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    pc_serial = models.CharField(max_length=100)
    action = models.CharField(max_length=10, choices=ACTION_CHOICES)
    details = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.action} - {self.pc_serial}"


