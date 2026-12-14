from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from billing.services import student_ledger, students_with_balance
from .models import Student
from .serializers import StudentSerializer


class StudentViewSet(viewsets.ModelViewSet):
    serializer_class = StudentSerializer
    # DELETE yo'q: o'quvchini o'chirmaymiz, is_active=False qilamiz
    http_method_names = ["get", "post", "put", "patch", "head", "options"]
    def get_queryset(self):
        return students_with_balance(Student.objects.all())
    @action(detail=True, methods=["get"])
    def ledger(self, request, pk=None):
        """GET /api/students/<id>/ledger/  - hisoblangan va to'langanlar tarixi"""
        return Response(student_ledger(self.get_object()))