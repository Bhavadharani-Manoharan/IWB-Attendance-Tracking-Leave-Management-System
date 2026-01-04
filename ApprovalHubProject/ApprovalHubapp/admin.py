from django.contrib import admin
from .models import *

# Register the Staff model
class StaffAdmin(admin.ModelAdmin):
    list_display = ('staff_id', 'email', 'name', 'position', 'department', 'mobile_number', 'dob', 'is_active', 'is_staff')  # Add fields to be displayed
    search_fields = ('email', 'name', 'staff_id')
    list_filter = ('is_staff', 'is_active', 'department', 'position')

    # You can customize ordering, if needed
    ordering = ('staff_id',)

# Register the Student model
class StudentAdmin(admin.ModelAdmin):
    list_display = ('reg_id', 'email', 'name', 'dob', 'mobile_number', 'department', 'attendance', 'is_active')  # Add fields to be displayed
    search_fields = ('email', 'name', 'reg_id')
    list_filter = ('is_active', 'attendance')

    # You can customize ordering, if needed
    ordering = ('reg_id',)

class ODLeaveFormAdmin(admin.ModelAdmin):
    list_display = ('student', 'staff', 'reason' ,'start_date','end_date')

class LeaveFormAdmin(admin.ModelAdmin):
    list_display = ('student', 'staff', 'reason' ,'start_date','end_date')

class PermissionFormAdmin(admin.ModelAdmin):
    list_display = ('student', 'staff', 'reason' ,'start_date','end_date')
# Register models with admin
admin.site.register(Staff, StaffAdmin)
admin.site.register(Student, StudentAdmin)
admin.site.register(ODLeaveForm, ODLeaveFormAdmin)
admin.site.register(LeaveForm, LeaveFormAdmin)
admin.site.register(PermissionForm, PermissionFormAdmin)