from django.shortcuts import render, redirect
from .models import Staff, Student, ODLeaveForm, PermissionForm, LeaveForm
from django.contrib import messages
from datetime import datetime
from itertools import chain

# Home page view
def home(request):
    if request.user.is_authenticated:
        return render(request, 'home.html', {'user': request.user})
    else:
        return redirect('/login')

# Handling Leave/OD/Permission form submission
def apply_form(request, form_type):
    if request.method == 'POST' and not request.user.is_staff:
        # Check if the student has enough attendance
        student = request.user.student  # Assuming the logged-in user is a student
        if student.attendance < 70:
            messages.error(request, "You cannot apply for leave or OD as your attendance is below 70%.")
            return redirect('home')
        # form = request.POST.get('form')
        posted_form = request.POST
        # Create the form based on the type (OD, Leave, Permission)
        if form_type == 'OD':
            form = ODLeaveForm(
                student=student,
                start_date=posted_form.get('start_date'),
                end_date=posted_form.get('end_date'),
                reason=posted_form.get('reason'),
                subject=posted_form.get('subject_detail')
            )

        elif form_type == 'Leave':
            form = LeaveForm(
                student=student,
                start_date=posted_form.get('start_date'),
                end_date=posted_form.get('end_date'),
                reason=posted_form.get('reason'),
                subject=posted_form.get('subject_detail')
                )
        elif form_type == 'Permission':
            form = PermissionForm(
                student=student,
                start_date=posted_form.get('start_date'),
                end_date=posted_form.get('end_date'),
                reason=posted_form.get('reason'),
                subject=posted_form.get('subject_detail')
                )

        # Populate the form with data and save it
        form.save()
        messages.success(request, f"Your {form_type} request has been submitted successfully!")
        return redirect('home')
    elif not request.user.is_staff:

        user = Student.objects.get(email=request.user.email)
        today_date = datetime.today().date()
        return render(request, 'apply_form.html', {'form_type': form_type,'user':user,'today_date':today_date})
    else:
        return redirect('/')

# Staff can approve the form (This could be done by verifying the staff member's department)
def approve_and_reject_form(request, form_type, form_id, approval_status, action):
    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('/')
    # Get the form based on ID
    form = None
    if form_type == 'OD Form':
        form = ODLeaveForm.objects.get(id=form_id)
    elif form_type == 'Leave Form':
        form = LeaveForm.objects.get(id=form_id)
    elif form_type == 'Permission Form':
        form = PermissionForm.objects.get(id=form_id)
        
    # Check if the staff's department matches the student's department
    if form:
        if form.student.department != request.user.staff.department:
            messages.error(request, "You do not have the required permission to approve this form.")
            return redirect('home')
        
        if action == 'Approve':
            print(approval_status)
            if approval_status == 'Approved by Staff':
                form.approval_status = 'Approved by HOD'
            elif approval_status == 'Approved by HOD':
                form.approval_status = 'Approved by Principal'
            elif approval_status == 'Pending':
                form.approval_status = 'Approved by Staff'
        elif action == 'Reject':
            if approval_status == 'Approved by Staff':
                form.approval_status = 'Rejected by HOD'
            elif approval_status == 'Approved by HOD':
                form.approval_status = 'Rejected by Principal'
            elif approval_status == 'Pending':
                form.approval_status = 'Rejected by Staff'
        print("Before saving:", form.approval_status)
        form.save()
        print("After saving:", form.approval_status)


        # Now forward the form to the HOD for approval
        messages.success(request, "Succesfull")
        return redirect('home')
    else:
        print('here')
        redirect('view_form_status')
    
# View the status of the submitted forms
def view_form_status(request):
    if request.user.is_authenticated:
        student = getattr(request.user, 'student', None)
        staff = getattr(request.user, 'staff', None)
        all_forms = []        
        form_sets = []
        if student:
            form_sets = [
                (ODLeaveForm.objects.filter(student=student), "OD Form"),
                (LeaveForm.objects.filter(student=student), "Leave Form"),
                (PermissionForm.objects.filter(student=student), "Permission Form"),
            ]
        elif staff:
            if staff.position == 'HOD':
                form_sets = [
                    (ODLeaveForm.objects.filter(approval_status="Approved by Staff",student__department=staff.department),"OD Form") ,
                    (LeaveForm.objects.filter(approval_status="Approved by Staff",student__department=staff.department),"Leave Form"),
                    (PermissionForm.objects.filter(approval_status="Approved by Staff",student__department=staff.department),"Permission Form"),
                ]
            elif staff.position == 'Principal':
                form_sets = [
                    (ODLeaveForm.objects.filter(approval_status="Approved by HOD"),"OD Form") ,
                    (LeaveForm.objects.filter(approval_status="Approved by HOD"),"Leave Form"),
                    (PermissionForm.objects.filter(approval_status="Approved by HOD"),"Permission Form"),
                ]
            else:
                form_sets = [
                    (ODLeaveForm.objects.filter(staff=staff), "OD Form"),
                    (LeaveForm.objects.filter(staff=staff), "Leave Form"),
                    (PermissionForm.objects.filter(staff=staff), "Permission Form"),
                ]
        # Process all forms in a single loop
        if form_sets:
            for form_queryset, form_type in form_sets:
                for form in form_queryset:
                    form.form_type = form_type  # Dynamically add form_type
                    all_forms.append(form)
        print(all_forms)
        return render(request, 'view_form_status.html', 
                      {'forms': all_forms,
                       'student': True if student else False,
                       'staff': True if staff else False})
    else:
        return redirect('/login')

def view_form(request, form_type, form_id):
    if request.user.is_authenticated:
        form = None
        if form_type == 'OD Form':
            form = ODLeaveForm.objects.get(id=form_id)
        elif form_type == 'Leave Form':
            form = LeaveForm.objects.get(id=form_id)
        elif form_type == 'Permission Form':
            form = PermissionForm.objects.get(id=form_id)
        form.form_type = form_type
        print(form.form_type)
        return render(request, 'view_form.html', {'form':form,'user':form.student})
    
def student_details(request,reg_id):
    if request.user.is_staff:
        student = Student.objects.get(reg_id=reg_id)
        return render(request,'student_details.html',{'student':student})
    else:
        messages.error(request,'You are not authorized to view student details.')
        return redirect('/')