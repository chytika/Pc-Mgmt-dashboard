# inventory/forms.py
from django import forms
from .models import PC
from nepali_datetime import date as NepaliDate
import datetime

class PCForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


     # Make Domain User optional
        self.fields['domain_user'].required = False  

        # Convert Gregorian to Nepali for display in the form
        for field in ['date', 'out_date', 'org_sys_install_date']:
            if self.instance.pk and getattr(self.instance, field):
                gregorian_date = getattr(self.instance, field)
                try:
                    nepali_date = NepaliDate.from_datetime_date(gregorian_date)
                    self.initial[field] = nepali_date.strftime('%Y-%m-%d')
                except Exception as e:
                    self.initial[field] = ''

        # Apply form-control class to all fields
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})

    def clean(self):
        cleaned_data = super().clean()

        # Convert Nepali date strings to Gregorian dates for storage
        for field in ['date', 'out_date', 'org_sys_install_date']:
            nepali_date_str = cleaned_data.get(field)
            if nepali_date_str:
                try:
                    # If input is already a Gregorian date, skip conversion
                    if isinstance(nepali_date_str, datetime.date):
                        continue

                    # Assume string input (YYYY-MM-DD BS from Nepali date picker)
                    year, month, day = map(int, str(nepali_date_str).split('-'))
                    nepali_date = NepaliDate(year, month, day)
                    cleaned_data[field] = nepali_date.to_datetime_date()
                except ValueError as e:
                    self.add_error(field, f"Invalid Nepali date format (YYYY-MM-DD): {e}")
                except Exception as e:
                    self.add_error(field, f"Error converting date: {e}")

        return cleaned_data

    class Meta:
        model = PC
        fields = [
            'serial_number', 'date', 'branch', 'department', 'ip_address', 'hostname',
            'remarks', 'out_date', 'brand', 'org_sys_install_date', 'bios_version',
            'ram', 'hdd', 'ssd', 'os_version', 'processor', 'model_no', 'domain_user',
            'setup_by', 'setup_complete'
        ]
        widgets = {
            'date': forms.TextInput(attrs={'class': 'nepali-date'}),
            'out_date': forms.TextInput(attrs={'class': 'nepali-date'}),
            'org_sys_install_date': forms.TextInput(attrs={'class': 'nepali-date'}),
            'remarks': forms.Textarea(attrs={'rows': 4}),
            'setup_complete': forms.CheckboxInput(),
        }