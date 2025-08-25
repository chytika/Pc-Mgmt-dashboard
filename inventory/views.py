from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required, user_passes_test
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User, Group, Permission
from django.contrib import messages
from django.db.models import Count, Q
from django.db.models.functions import ExtractMonth
from .models import PC, PCLog
from .forms import PCForm
import pandas as pd
from django.http import HttpResponse
from django.core.paginator import Paginator
from datetime import datetime
import json
from django.db.models.functions import Cast
from django.db.models import IntegerField
from django import forms
from django.contrib.admin.models import LogEntry, ADDITION, CHANGE, DELETION
from django.contrib.contenttypes.models import ContentType

# ------------------------
# Helper function
# ------------------------
def safe_parse_date(value):
    if pd.isna(value) or value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    try:
        parsed = pd.to_datetime(str(value).strip(" ,"), errors="coerce")
        if pd.isna(parsed):
            return None
        return parsed.date()
    except Exception:
        return None

# ------------------------
# Home / Auth
# ------------------------
def home(request):
    return render(request, 'home.html')

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Registration failed. Please check your input.')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, 'Login successful!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('home')

# ------------------------
# Dashboard
# ------------------------
@login_required
def dashboard(request):
    search_query = request.GET.get('search', '')
    pcs = PC.objects.annotate(
        serial_as_int=Cast('serial_number', IntegerField())
    ).order_by('serial_as_int')

    if search_query:
        pcs = pcs.filter(
            Q(serial_number__icontains=search_query) |
            Q(ip_address__icontains=search_query) |
            Q(hostname__icontains=search_query) |
            Q(branch__icontains=search_query) |
            Q(department__icontains=search_query)
        )

    total_pcs = pcs.count()
    paginator = Paginator(pcs, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    current_date = datetime.now()
    fiscal_year_start = current_date.replace(month=4, day=1) if current_date.month >= 4 else current_date.replace(year=current_date.year-1, month=4, day=1)
    fiscal_year_end = fiscal_year_start.replace(year=fiscal_year_start.year + 1, month=3, day=31)
    fiscal_year = f"{fiscal_year_start.year}-{fiscal_year_end.year}"

    monthly_counts = pcs.filter(date__range=[fiscal_year_start, fiscal_year_end]).annotate(
        month=ExtractMonth('date')
    ).values('month').annotate(count=Count('id')).order_by('month')

    month_names = {
        1: 'January', 2: 'February', 3: 'March', 4: 'April',
        5: 'May', 6: 'June', 7: 'July', 8: 'August',
        9: 'September', 10: 'October', 11: 'November', 12: 'December'
    }
    monthly_labels = [month_names.get(int(item['month']), 'Unknown') for item in monthly_counts]
    monthly_data = [item['count'] for item in monthly_counts]

    return render(request, 'dashboard.html', {
        'page_obj': page_obj,
        'total_pcs': total_pcs,
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_data': json.dumps(monthly_data),
        'fiscal_year': fiscal_year,
        'search_query': search_query
    })

# ------------------------
# Add PC
# ------------------------
@login_required
@permission_required('add_pc', raise_exception=True)
def add_pc(request):
    if request.method == 'POST':
        form = PCForm(request.POST)
        if form.is_valid():
            pc = form.save(commit=False)
            pc.created_by = request.user
            pc.save()
            PCLog.objects.create(
                user=request.user,
                pc_serial=pc.serial_number,
                action='ADD',
                details=f"Added PC: {pc.hostname}, IP: {pc.ip_address}"
            )
            messages.success(request, 'PC added successfully!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Error adding PC. Please check your input.')
    else:
        form = PCForm()
    return render(request, 'pc_form.html', {'form': form})

# ------------------------
# Edit PC
# ------------------------
@login_required
@permission_required('change_pc', raise_exception=True)
def edit_pc(request, pk):
    pc = get_object_or_404(PC, pk=pk)
    old_data = f"S.No {pc.serial_number}, IP {pc.ip_address}, Hostname {pc.hostname}"
    
    if request.method == 'POST':
        form = PCForm(request.POST, instance=pc)
        if form.is_valid():
            form.save()
            PCLog.objects.create(
                user=request.user,
                pc_serial=pc.serial_number,
                action='EDIT',
                details=f"Edited PC. Old: [{old_data}] New: {form.cleaned_data}"
            )
            messages.success(request, 'PC updated successfully!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Error updating PC. Please check your input.')
    else:
        form = PCForm(instance=pc)
    return render(request, 'pc_form.html', {'form': form})

# ------------------------
# Delete PC
# ------------------------
@login_required
@permission_required('delete_pc', raise_exception=True)
def delete_pc(request, pk):
    pc = get_object_or_404(PC, pk=pk)
    if request.method == 'POST':
        PCLog.objects.create(
            user=request.user,
            pc_serial=pc.serial_number,
            action='DELETE',
            details=f"Deleted PC: {pc.hostname}, IP: {pc.ip_address}"
        )
        pc.delete()
        messages.success(request, 'PC deleted successfully!')
        return redirect('dashboard')
    return render(request, 'delete_confirm.html', {'pc': pc})

# ------------------------
# Bulk Delete PC
# ------------------------
@login_required
@permission_required('inventory.delete_pc', raise_exception=True)
def bulk_delete_pc(request):
    if request.method == 'POST':
        selected_ids = request.POST.getlist('selected_pcs')
        print(f"Received selected_ids: {selected_ids}")  # Debug output
        if selected_ids:
            pcs = PC.objects.filter(id__in=selected_ids)
            if pcs.exists():
                for pc in pcs:
                    PCLog.objects.create(
                        user=request.user,
                        pc_serial=pc.serial_number,
                        action='DELETE',
                        details=f"Deleted PC: {pc.hostname}, IP: {pc.ip_address}"
                    )
                pcs.delete()
                messages.success(request, f'{len(selected_ids)} PC(s) deleted successfully!')
            else:
                messages.warning(request, 'No valid PCs found for deletion.')
        else:
            messages.warning(request, 'No PCs selected for deletion.')
    else:
        messages.error(request, 'Invalid request method.')
    return redirect('dashboard')

# ------------------------
# Import Excel
# ------------------------
@login_required
@permission_required('inventory.add_pc', raise_exception=True)
def import_excel(request):
    if request.method == 'POST' and request.FILES.get('excel_file'):
        try:
            df = pd.read_excel(request.FILES['excel_file'])
            required_columns = ['S.No', 'Date', 'Branch', 'Department', 'IP', 'Hostname', 'Brand', 'BIOS Version',
                                'RAM', 'HDD', 'OS Version', 'processor', 'Model No.', 'Domain User', 'Setup By']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                raise ValueError(f"Missing columns: {', '.join(missing_columns)}")

            imported_count = 0
            skipped_count = 0
            for _, row in df.iterrows():
                pc_data = {
                    'serial_number': str(row.get('S.No', '')),
                    'date': safe_parse_date(row.get('Date')),
                    'branch': str(row.get('Branch', '')),
                    'department': str(row.get('Department', '')),
                    'ip_address': str(row.get('IP', '')),
                    'hostname': str(row.get('Hostname', '')),
                    'remarks': str(row.get('Remarks', '')) if pd.notna(row.get('Remarks')) else '',
                    'out_date': safe_parse_date(row.get('Out Date')),
                    'brand': str(row.get('Brand', '')),
                    'org_sys_install_date': safe_parse_date(row.get('Org sys install Date')),
                    'bios_version': str(row.get('BIOS Version', '')),
                    'ram': str(row.get('RAM', '')),
                    'hdd': str(row.get('HDD', '')),
                    'ssd': str(row.get('SSD', '')) if pd.notna(row.get('SSD')) else '',
                    'os_version': str(row.get('OS Version', '')),
                    'processor': str(row.get('processor', '')),
                    'model_no': str(row.get('Model No.', '')),
                    'domain_user': str(row.get('Domain User', '')) if pd.notna(row.get('Domain User')) else '',
                    'setup_by': str(row.get('Setup By', '')),
                    'created_by': request.user,
                    'setup_complete': bool(row.get('setup_complete', False))
                }
                if PC.objects.filter(serial_number=pc_data['serial_number']).exists() or \
                   PC.objects.filter(ip_address=pc_data['ip_address']).exists():
                    skipped_count += 1
                    continue

                pc = PC.objects.create(**pc_data)
                imported_count += 1
                PCLog.objects.create(
                    user=request.user,
                    pc_serial=pc.serial_number,
                    action='IMPORT',
                    details=f"Imported via Excel: {pc.hostname}, IP: {pc.ip_address}"
                )

            if imported_count > 0:
                messages.success(request, f'Data imported! {imported_count} new, {skipped_count} skipped.')
            else:
                messages.warning(request, f'No new records imported. {skipped_count} skipped.')
        except Exception as e:
            messages.error(request, f'Error importing data: {str(e)}')
        return redirect('dashboard')
    return render(request, 'dashboard.html', {'import_form': True})

# ------------------------
# Export Excel
# ------------------------
@login_required
@permission_required('view_pc', raise_exception=True)
def export_excel(request):
    pcs = PC.objects.all()
    data = []
    for pc in pcs:
        data.append({
            'S.No': pc.serial_number,
            'Date': pc.date,
            'Branch': pc.branch,
            'Department': pc.department,
            'IP': pc.ip_address,
            'Hostname': pc.hostname,
            'Remarks': pc.remarks,
            'Out Date': pc.out_date,
            'Brand': pc.brand,
            'Org sys install Date': pc.org_sys_install_date,
            'BIOS Version': pc.bios_version,
            'RAM': pc.ram,
            'HDD': pc.hdd,
            'SSD': pc.ssd,
            'OS Version': pc.os_version,
            'processor': pc.processor,
            'Model No.': pc.model_no,
            'Domain User': pc.domain_user,
            'Setup By': pc.setup_by
        })
    df = pd.DataFrame(data)
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=file.xlsx'
    df.to_excel(response, index=False)
    return response

# ------------------------
# Lock Screen
# ------------------------
@login_required
def lock_screen(request):
    if request.method == 'POST':
        password = request.POST.get('password')
        user = request.user
        if user.check_password(password):
            messages.success(request, 'Session unlocked!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid password.')
    return render(request, 'lockscreen.html')

# ------------------------
# View PC Logs (Superadmin only)
# ------------------------
@login_required
@permission_required('is_superuser', raise_exception=True)
def pc_logs(request):
    logs = PCLog.objects.all().order_by('-timestamp')
    return render(request, 'pc_logs.html', {'logs': logs})

# ------------------------
# User Management
# ------------------------
class UserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, required=False, label="Password (leave blank to keep unchanged)")
    groups = forms.ModelMultipleChoiceField(
        queryset=Group.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Roles"
    )
    user_permissions = forms.ModelMultipleChoiceField(
        queryset=Permission.objects.filter(content_type__app_label__in=['auth', 'inventory']),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Permissions"
    )

    class Meta:
        model = User
        fields = ['username', 'password', 'groups', 'user_permissions']

@login_required
@permission_required('auth.add_user', raise_exception=True)
def add_user(request):
    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            if form.cleaned_data['password']:
                user.set_password(form.cleaned_data['password'])
            user.save()
            user.groups.set(form.cleaned_data['groups'])
            user.user_permissions.set(form.cleaned_data['user_permissions'])
            LogEntry.objects.log_action(
                user_id=request.user.id,
                content_type_id=ContentType.objects.get_for_model(User).pk,
                object_id=user.id,
                object_repr=user.username,
                action_flag=ADDITION,
                change_message=f"Created user '{user.username}' with roles: {', '.join(g.name for g in form.cleaned_data['groups'])}, permissions: {', '.join(p.codename for p in form.cleaned_data['user_permissions'])}"
            )
            messages.success(request, 'User added successfully.')
            return redirect('manage_users')
        else:
            messages.error(request, 'Error adding user. Please check the form.')
    else:
        form = UserForm()
    return render(request, 'add_user.html', {'form': form})

@login_required
@permission_required('auth.change_user', raise_exception=True)
def edit_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        form = UserForm(request.POST, instance=user)
        if form.is_valid():
            user = form.save(commit=False)
            if form.cleaned_data['password']:
                user.set_password(form.cleaned_data['password'])
            user.save()
            user.groups.set(form.cleaned_data['groups'])
            user.user_permissions.set(form.cleaned_data['user_permissions'])
            LogEntry.objects.log_action(
                user_id=request.user.id,
                content_type_id=ContentType.objects.get_for_model(User).pk,
                object_id=user.id,
                object_repr=user.username,
                action_flag=CHANGE,
                change_message=f"Updated user '{user.username}' with roles: {', '.join(g.name for g in form.cleaned_data['groups'])}, permissions: {', '.join(p.codename for p in form.cleaned_data['user_permissions'])}"
            )
            messages.success(request, 'User updated successfully.')
            return redirect('manage_users')
        else:
            messages.error(request, 'Error updating user. Please check the form.')
    else:
        form = UserForm(instance=user)
    return render(request, 'edit_user.html', {'form': form, 'user': user})

@login_required
@permission_required('auth.delete_user', raise_exception=True)
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        if user != request.user:
            LogEntry.objects.log_action(
                user_id=request.user.id,
                content_type_id=ContentType.objects.get_for_model(User).pk,
                object_id=user.id,
                object_repr=user.username,
                action_flag=DELETION,
                change_message=f"Deleted user '{user.username}'"
            )
            user.delete()
            messages.success(request, 'User deleted successfully.')
        else:
            messages.error(request, 'You cannot delete your own account.')
        return redirect('manage_users')
    return render(request, 'confirm_delete_user.html', {'user': user})

@login_required
@permission_required('auth.delete_user', raise_exception=True)
def bulk_delete_user(request):
    if request.method == 'POST':
        user_ids = request.POST.getlist('selected_users')
        if user_ids:
            users_to_delete = User.objects.filter(id__in=user_ids).exclude(id=request.user.id)
            for user in users_to_delete:
                LogEntry.objects.log_action(
                    user_id=request.user.id,
                    content_type_id=ContentType.objects.get_for_model(User).pk,
                    object_id=user.id,
                    object_repr=user.username,
                    action_flag=DELETION,
                    change_message=f"Deleted user '{user.username}' via bulk delete"
                )
            users_to_delete.delete()
            messages.success(request, 'Selected users deleted successfully.')
        else:
            messages.error(request, 'No users selected for deletion.')
        return redirect('manage_users')
    return redirect('manage_users')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def manage_users(request):
    search_query = request.GET.get('search', '')
    users = User.objects.all().order_by('username')

    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    return render(request, 'manage_users.html', {
        'users': users,
        'search_query': search_query
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def reset_user_password(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        if new_password and confirm_password and new_password == confirm_password:
            user.set_password(new_password)
            user.save()
            LogEntry.objects.log_action(
                user_id=request.user.id,
                content_type_id=ContentType.objects.get_for_model(User).pk,
                object_id=user.id,
                object_repr=user.username,
                action_flag=CHANGE,
                change_message=f"Reset password for user '{user.username}'"
            )
            messages.success(request, f"Password for {user.username} has been reset successfully.")
            return redirect('manage_users')
        else:
            messages.error(request, "Passwords do not match or are invalid.")
    return render(request, 'reset_password.html', {'target_user': user})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def user_logs(request):
    logs = LogEntry.objects.filter(
        content_type_id=ContentType.objects.get_for_model(User).pk
    ).select_related('user').order_by('-action_time')
    paginator = Paginator(logs, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'user_logs.html', {'logs': page_obj})