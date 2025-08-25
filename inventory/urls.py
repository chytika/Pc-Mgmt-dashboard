
# # inventory/urls.py
# from django.urls import path
# from . import views

# urlpatterns = [
#     path('', views.home, name='home'),
#     path('login/', views.login_view, name='login'),
#     path('register/', views.register, name='register'),
#     path('logout/', views.logout_view, name='logout'),
#     path('dashboard/', views.dashboard, name='dashboard'),
#     path('add/', views.add_pc, name='add_pc'),
#     path('edit/<int:pk>/', views.edit_pc, name='edit_pc'),
#     path('delete/<int:pk>/', views.delete_pc, name='delete_pc'),
#     path('lock/', views.lock_screen, name='lock_screen'),
#     path('import-excel/', views.import_excel, name='import_excel'),
#     path('export-excel/', views.export_excel, name='export_excel'),
#     path('pc-logs/', views.pc_logs, name='pc_logs'),
#     path('bulk-delete/', views.bulk_delete_pc, name='bulk_delete_pc'),
#     path('manage-users/', views.manage_users, name='manage_users'),
#     path('user/<int:user_id>/reset-password/', views.reset_user_password, name='reset_user_password'),

# ]

from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('add/', views.add_pc, name='add_pc'),
    path('edit/<int:pk>/', views.edit_pc, name='edit_pc'),
    path('delete/<int:pk>/', views.delete_pc, name='delete_pc'),
    path('lock/', views.lock_screen, name='lock_screen'),
    path('import-excel/', views.import_excel, name='import_excel'),
    path('export-excel/', views.export_excel, name='export_excel'),
    path('pc-logs/', views.pc_logs, name='pc_logs'),
    path('bulk-delete/', views.bulk_delete_pc, name='bulk_delete_pc'),
    path('manage-users/', views.manage_users, name='manage_users'),
    path('user/<int:user_id>/reset-password/', views.reset_user_password, name='reset_user_password'),
    path('add-user/', views.add_user, name='add_user'),
    path('edit-user/<int:user_id>/', views.edit_user, name='edit_user'),
    path('delete-user/<int:user_id>/', views.delete_user, name='delete_user'),
    path('bulk-delete-user/', views.bulk_delete_user, name='bulk_delete_user'),
    path('user-logs/', views.user_logs, name='user_logs'),
]