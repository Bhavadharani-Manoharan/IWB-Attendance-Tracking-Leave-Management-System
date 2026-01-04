from django.contrib.auth.backends import ModelBackend
from ApprovalHubapp.models import Staff, Student

class StaffStudentBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        user = None
        
        if Student.objects.filter(email=username).exists():
            user = Student.objects.get(email=username)
        elif Staff.objects.filter(email=username).exists():
            user = Staff.objects.get(email=username)

        if user and user.check_password(password):
            return user
        return None

    def get_user(self, user_id):
        user = None
        
        if Student.objects.filter(pk=user_id).exists():
            user = Student.objects.get(pk=user_id)
        elif Staff.objects.filter(pk=user_id).exists():
            user = Staff.objects.get(pk=user_id)
        
        return user