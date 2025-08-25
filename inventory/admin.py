from django.contrib import admin

# Register your models here.

from .models import PCLog

@admin.register(PCLog)
class PCLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'pc_serial', 'timestamp')
    list_filter = ('action', 'timestamp', 'user')
