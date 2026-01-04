from django.shortcuts import render
from ApprovalHubapp.models import *
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
import csv
import datetime

def upload_users(request):
    if request:
        csv_file_path = "D:/bava_SNS/data.csv"

        try:
            with open(csv_file_path, mode="r", encoding="utf-8") as file:
                reader = csv.DictReader(file)

                for row in reader:
                    email = row.get("email")
                    name = row.get("name")
                    dob_str = row.get("dob")
                    mobile_number = row.get("mobile_number")

                    dob = None
                    if dob_str:
                        try:
                            dob = datetime.datetime.strptime(dob_str, "%Y-%m-%d").date()
                        except ValueError:
                            messages.error(request, f"Invalid date format for {name}: {dob_str}")
                            continue  # Skip this row if the date is invalid

                    if "staff_id" in row and row["staff_id"]:
                        staff_id = row["staff_id"]
                        position = row.get("position", "")
                        department = row.get("department", "")

                        # Use create_user() if you have a custom manager, else use create()
                        Staff.objects.create_user(
                            staff_id=staff_id,
                            email=email,
                            name=name,
                            dob=dob,
                            mobile_number=mobile_number,
                            position=position,
                            department=department,
                            is_staff=True
                        )

                    elif "reg_id" in row and row["reg_id"]:
                        reg_id = row["reg_id"]
                        attendance = row.get("attendance", "")
                        assigned_staff = Staff.objects.get(staff_id=row["assigned_staff"])
                        # Use create_user() if Student has a custom manager, else use create()
                        Student.objects.create_user(
                            reg_id=reg_id,
                            email=email,
                            name=name,
                            dob=dob,
                            mobile_number=mobile_number,
                            attendance=attendance,
                            asigned_staff=assigned_staff,
                        )

            messages.success(request, "Data uploaded successfully!")
            return redirect("home")

        except Exception as e:
            print(f"Error uploading data: {str(e)}")
            messages.error(request, f"Error uploading data: {str(e)}")
            return redirect("home")

    return render(request, "upload_users.html")

def logout_view(request):
    logout(request)
    print('here ')
    return redirect('login')

def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(request, email=email, password=password)
        print(user)
        if user is not None:
            login(request, user)
            request.session['user_id'] = user.id
            print('authenticate')
            return redirect('home')  
        else:
            print('not_authenticated')
            messages.error(request, "Invalid email or password")

    return render(request, 'login.html')