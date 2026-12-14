from rest_framework import mixins, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Payment
from .serializers import PaymentSerializer
from .services import get_debtors, monthly_report, unpaid_since


class PaymentViewSet(mixins.CreateModelMixin, mixins.ListModelMixin,mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """Faqat yaratish va o'qish. Tahrirlash/o'chirish yo'q: tarix o'zgarmas."""
    queryset = Payment.objects.select_related("student")
    serializer_class = PaymentSerializer
    def get_queryset(self):
        qs = super().get_queryset()
        student_id = self.request.query_params.get("student")
        return qs.filter(student_id=student_id) if student_id else qs
class DebtorsView(APIView):
    def get(self, request):
        data = [{"id": s.id, "full_name": s.full_name, "debt": -s.balance,
                 "since": unpaid_since(s)} for s in get_debtors()]
        return Response(data)
class MonthlyReportView(APIView):
    def get(self, request, year, month):
        if not 1 <= month <= 12:
            raise ValidationError("Oy 1 dan 12 gacha bo'lsin")
        return Response(monthly_report(year, month))
