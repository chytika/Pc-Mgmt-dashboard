
# inventory/views.py
# from django.shortcuts import render, redirect, get_object_or_404
# from django.contrib.auth.decorators import login_required, permission_required
# from django.contrib.auth import login, authenticate, logout
# from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
# from django.contrib import messages
# from django.db.models import Count, Q
# from .models import PC
# from .forms import PCForm
# import pandas as pd
# from django.http import HttpResponse
# from django.core.paginator import Paginator
# from datetime import datetime
# import json

# # ✅ Safe date parser
# def safe_parse_date(value):
#     if pd.isna(value) or value is None:
#         return None
#     if isinstance(value, datetime):  # already datetime
#         return value.date()
#     try:
#         parsed = pd.to_datetime(str(value).strip(" ,"), errors="coerce")
#         if pd.isna(parsed):
#             return None
#         return parsed.date()
#     except Exception:
#         return None


# def home(request):
#     return render(request, 'home.html')


# def register(request):
#     if request.method == 'POST':
#         form = UserCreationForm(request.POST)
#         if form.is_valid():
#             user = form.save()
#             login(request, user)
#             messages.success(request, 'Registration successful!')
#             return redirect('dashboard')
#         else:
#             messages.error(request, 'Registration failed. Please check your input.')
#     else:
#         form = UserCreationForm()
#     return render(request, 'register.html', {'form': form})


# def login_view(request):
#     if request.method == 'POST':
#         form = AuthenticationForm(request, data=request.POST)
#         if form.is_valid():
#             user = form.get_user()
#             login(request, user)
#             messages.success(request, 'Login successful!')
#             return redirect('dashboard')
#         else:
#             messages.error(request, 'Invalid username or password.')
#     else:
#         form = AuthenticationForm()
#     return render(request, 'login.html', {'form': form})


# def logout_view(request):
#     logout(request)
#     messages.success(request, 'Logged out successfully!')
#     return redirect('home')


# # ✅ Now all logged-in users can view the dashboard (removed permission check)
# @login_required
# def dashboard(request):
#     search_query = request.GET.get('search', '')
#     pcs = PC.objects.all().order_by('serial_number')   # show all PCs

#     if search_query:
#         pcs = pcs.filter(
#             Q(serial_number__icontains=search_query) |
#             Q(ip_address__icontains=search_query) |
#             Q(hostname__icontains=search_query) |
#             Q(branch__icontains=search_query) |
#             Q(department__icontains=search_query)
#         )

#     paginator = Paginator(pcs, 10)
#     page_number = request.GET.get('page')
#     page_obj = paginator.get_page(page_number)

#     # Fiscal year calculation
#     current_date = datetime.now()
#     fiscal_year_start = current_date.replace(month=4, day=1) if current_date.month >= 4 else current_date.replace(year=current_date.year-1, month=4, day=1)
#     fiscal_year_end = fiscal_year_start.replace(year=fiscal_year_start.year + 1, month=3, day=31)
#     fiscal_year = f"{fiscal_year_start.year}-{fiscal_year_end.year}"

#     # Monthly aggregation
#     monthly_counts = pcs.filter(date__range=[fiscal_year_start, fiscal_year_end]).extra(
#         {'month': "strftime('%%m', date)"}
#     ).values('month').annotate(count=Count('id')).order_by('month')

#     month_names = {
#         '01': 'January', '02': 'February', '03': 'March', '04': 'April',
#         '05': 'May', '06': 'June', '07': 'July', '08': 'August',
#         '09': 'September', '10': 'October', '11': 'November', '12': 'December'
#     }
#     monthly_labels = [month_names.get(item['month'], 'Unknown') for item in monthly_counts]
#     monthly_data = [item['count'] for item in monthly_counts]

#     return render(request, 'dashboard.html', {
#         'page_obj': page_obj,
#         'monthly_labels': json.dumps(monthly_labels),
#         'monthly_data': json.dumps(monthly_data),
#         'fiscal_year': fiscal_year,
#         'search_query': search_query
#     })


# # ✅ Keep permissions for data modification
# @login_required
# @permission_required('inventory.add_pc', raise_exception=True)
# def add_pc(request):
#     if request.method == 'POST':
#         form = PCForm(request.POST)
#         if form.is_valid():
#             pc = form.save(commit=False)
#             pc.created_by = request.user
#             pc.save()
#             messages.success(request, 'PC added successfully!')
#             return redirect('dashboard')
#         else:
#             messages.error(request, 'Error adding PC. Please check your input.')
#     else:
#         form = PCForm()
#     return render(request, 'pc_form.html', {'form': form})


# @login_required
# @permission_required('inventory.change_pc', raise_exception=True)
# def edit_pc(request, pk):
#     pc = get_object_or_404(PC, pk=pk)  # removed created_by filter
#     if request.method == 'POST':
#         form = PCForm(request.POST, instance=pc)
#         if form.is_valid():
#             form.save()
#             messages.success(request, 'PC updated successfully!')
#             return redirect('dashboard')
#         else:
#             messages.error(request, 'Error updating PC. Please check your input.')
#     else:
#         form = PCForm(instance=pc)
#     return render(request, 'pc_form.html', {'form': form})


# @login_required
# @permission_required('inventory.delete_pc', raise_exception=True)
# def delete_pc(request, pk):
#     pc = get_object_or_404(PC, pk=pk)  # removed created_by filter
#     if request.method == 'POST':
#         pc.delete()
#         messages.success(request, 'PC deleted successfully!')
#         return redirect('dashboard')
#     return render(request, 'delete_confirm.html', {'pc': pc})


# # ✅ Import & Export (restricted by permission)
# @login_required
# @permission_required('inventory.add_pc', raise_exception=True)
# def import_excel(request):
#     if request.method == 'POST' and request.FILES.get('excel_file'):
#         try:
#             df = pd.read_excel(request.FILES['excel_file'])
#             required_columns = ['S.No', 'Date', 'Branch', 'Department', 'IP', 'Hostname', 'Brand', 'BIOS Version',
#                                 'RAM', 'HDD', 'OS Version', 'processor', 'Model No.', 'Domain User', 'Setup By']
#             missing_columns = [col for col in required_columns if col not in df.columns]
#             if missing_columns:
#                 raise ValueError(f"Missing columns: {', '.join(missing_columns)}")

#             imported_count = 0
#             skipped_count = 0
#             for _, row in df.iterrows():
#                 pc_data = {
#                     'serial_number': str(row.get('S.No', '')),
#                     'date': safe_parse_date(row.get('Date')),
#                     'branch': str(row.get('Branch', '')),
#                     'department': str(row.get('Department', '')),
#                     'ip_address': str(row.get('IP', '')),
#                     'hostname': str(row.get('Hostname', '')),
#                     'remarks': str(row.get('Remarks', '')) if pd.notna(row.get('Remarks')) else '',
#                     'out_date': safe_parse_date(row.get('Out Date')),
#                     'brand': str(row.get('Brand', '')),
#                     'org_sys_install_date': safe_parse_date(row.get('Org sys install Date')),
#                     'bios_version': str(row.get('BIOS Version', '')),
#                     'ram': str(row.get('RAM', '')),
#                     'hdd': str(row.get('HDD', '')),
#                     'ssd': str(row.get('SSD', '')) if pd.notna(row.get('SSD')) else '',
#                     'os_version': str(row.get('OS Version', '')),
#                     'processor': str(row.get('processor', '')),
#                     'model_no': str(row.get('Model No.', '')),
#                     'domain_user': str(row.get('Domain User', '')) if pd.notna(row.get('Domain User')) else '',
#                     'setup_by': str(row.get('Setup By', '')),
#                     'created_by': request.user,
#                     'setup_complete': bool(row.get('setup_complete', False))
#                 }
#                 if PC.objects.filter(serial_number=pc_data['serial_number']).exists() or \
#                    PC.objects.filter(ip_address=pc_data['ip_address']).exists():
#                     skipped_count += 1
#                     continue
#                 PC.objects.create(**pc_data)
#                 imported_count += 1

#             if imported_count > 0:
#                 messages.success(request, f'Data imported successfully! {imported_count} new records added. {skipped_count} skipped.')
#             else:
#                 messages.warning(request, f'No new records imported. {skipped_count} skipped.')
#         except Exception as e:
#             messages.error(request, f'Error importing data: {str(e)}')
#         return redirect('dashboard')
#     return render(request, 'dashboard.html', {'import_form': True})


# @login_required
# @permission_required('inventory.view_pc', raise_exception=True)
# def export_excel(request):
#     pcs = PC.objects.all()   # export all PCs
#     data = []
#     for pc in pcs:
#         data.append({
#             'S.No': pc.serial_number,
#             'Date': pc.date,
#             'Branch': pc.branch,
#             'Department': pc.department,
#             'IP': pc.ip_address,
#             'Hostname': pc.hostname,
#             'Remarks': pc.remarks,
#             'Out Date': pc.out_date,
#             'Brand': pc.brand,
#             'Org sys install Date': pc.org_sys_install_date,
#             'BIOS Version': pc.bios_version,
#             'RAM': pc.ram,
#             'HDD': pc.hdd,
#             'SSD': pc.ssd,
#             'OS Version': pc.os_version,
#             'processor': pc.processor,
#             'Model No.': pc.model_no,
#             'Domain User': pc.domain_user,
#             'Setup By': pc.setup_by
#         })
#     df = pd.DataFrame(data)
#     response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
#     response['Content-Disposition'] = 'attachment; filename=file.xlsx'
#     df.to_excel(response, index=False)
#     return response


# @login_required
# def lock_screen(request):
#     if request.method == 'POST':
#         password = request.POST.get('password')
#         user = request.user
#         if user.check_password(password):
#             messages.success(request, 'Session unlocked!')
#             return redirect('dashboard')
#         else:
#             messages.error(request, 'Invalid password.')
#     return render(request, 'lockscreen.html')



# inventory/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.db.models import Count, Q
from .models import PC, PCLog
from .forms import PCForm
import pandas as pd
from django.http import HttpResponse
from django.core.paginator import Paginator
from datetime import datetime
import json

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
# Dashboard (All users)
# ------------------------
@login_required
def dashboard(request):
    search_query = request.GET.get('search', '')
    pcs = PC.objects.all().order_by('serial_number')

    if search_query:
        pcs = pcs.filter(
            Q(serial_number__icontains=search_query) |
            Q(ip_address__icontains=search_query) |
            Q(hostname__icontains=search_query) |
            Q(branch__icontains=search_query) |
            Q(department__icontains=search_query)
        )

    total_pcs = pcs.count()  # total PCs after search filter
    
    paginator = Paginator(pcs, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    

    # Fiscal year calculation
    current_date = datetime.now()
    fiscal_year_start = current_date.replace(month=4, day=1) if current_date.month >= 4 else current_date.replace(year=current_date.year-1, month=4, day=1)
    fiscal_year_end = fiscal_year_start.replace(year=fiscal_year_start.year + 1, month=3, day=31)
    fiscal_year = f"{fiscal_year_start.year}-{fiscal_year_end.year}"

    # Monthly aggregation
    monthly_counts = pcs.filter(date__range=[fiscal_year_start, fiscal_year_end]).extra(
        {'month': "strftime('%%m', date)"}
    ).values('month').annotate(count=Count('id')).order_by('month')

    month_names = {
        '01': 'January', '02': 'February', '03': 'March', '04': 'April',
        '05': 'May', '06': 'June', '07': 'July', '08': 'August',
        '09': 'September', '10': 'October', '11': 'November', '12': 'December'
    }
    monthly_labels = [month_names.get(item['month'], 'Unknown') for item in monthly_counts]
    monthly_data = [item['count'] for item in monthly_counts]

    return render(request, 'dashboard.html', {
        'page_obj': page_obj,
        'total_pcs': total_pcs,              # <-- pass total PCs
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_data': json.dumps(monthly_data),
        'fiscal_year': fiscal_year,
        'search_query': search_query
    })

# ------------------------
# Add PC
# ------------------------
@login_required
@permission_required('inventory.add_pc', raise_exception=True)
def add_pc(request):
    if request.method == 'POST':
        form = PCForm(request.POST)
        if form.is_valid():
            pc = form.save(commit=False)
            pc.created_by = request.user
            pc.save()

            # Log the addition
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
@permission_required('inventory.change_pc', raise_exception=True)
def edit_pc(request, pk):
    pc = get_object_or_404(PC, pk=pk)
    old_data = f"S.No {pc.serial_number}, IP {pc.ip_address}, Hostname {pc.hostname}"
    
    if request.method == 'POST':
        form = PCForm(request.POST, instance=pc)
        if form.is_valid():
            form.save()

            # Log the edit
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
# @login_required
# @permission_required('inventory.delete_pc', raise_exception=True)
# def delete_pc(request, pk):
#     pc = get_object_or_404(PC, pk=pk)
#     if request.method == 'POST':
#         # Log the deletion
#         PCLog.objects.create(
#             user=request.user,
#             pc_serial=pc.serial_number,
#             action='DELETE',
#             details=f"Deleted PC: {pc.hostname}, IP: {pc.ip_address}"
#         )
#         pc.delete()
#         messages.success(request, 'PC deleted successfully!')
#         return redirect('dashboard')
#     return render(request, 'delete_confirm.html', {'pc': pc})

@login_required
@permission_required('inventory.delete_pc', raise_exception=True)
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
# bulk_delete
# ------------------------

@login_required
@permission_required('inventory.delete_pc', raise_exception=True)
def bulk_delete_pc(request):
    if request.method == 'POST':
        selected_ids = request.POST.getlist('selected_pcs')
        pcs = PC.objects.filter(id__in=selected_ids)
        for pc in pcs:
            PCLog.objects.create(
                user=request.user,
                pc_serial=pc.serial_number,
                action='DELETE',
                details=f"Deleted PC: {pc.hostname}, IP: {pc.ip_address}"
            )
        pcs.delete()
        messages.success(request, f'{len(selected_ids)} PC(s) deleted successfully!')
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

                # Log each imported PC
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
@permission_required('inventory.view_pc', raise_exception=True)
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
# Lock screen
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



