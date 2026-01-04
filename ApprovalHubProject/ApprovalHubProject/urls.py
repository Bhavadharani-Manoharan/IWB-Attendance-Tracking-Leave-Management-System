from django.contrib import admin
from django.urls import path
from ApprovalHubapp.views import *
from ApprovalHubapp.auth_views import *

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('login/', user_login, name='login'),
    path('logout/', logout_view, name='logout'),
    path('upload_users/', upload_users, name='upload_users'),
    
    # Apply form URL
    path('apply_form/<str:form_type>/', apply_form, name='apply_form'),

    # Approve form URL
    path('approve_form/<int:form_id>/<str:form_type>/<str:approval_status>/<str:action>/', approve_and_reject_form, name='approve_and_reject_form'),

    # student details
    path('student_details/<str:reg_id>/',student_details,name='student_details'),
   
    #view form
    path('view_form/<int:form_id>/<str:form_type>/', view_form, name='view_form'),

    # View form status
    path('view_form_status/', view_form_status, name='view_form_status'),
]
