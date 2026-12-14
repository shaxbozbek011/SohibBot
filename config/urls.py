from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from billing.views import DebtorsView, MonthlyReportView, PaymentViewSet
from students.views import StudentViewSet


router = DefaultRouter()
router.register("students", StudentViewSet, basename="student")
router.register("payments", PaymentViewSet, basename="payment")
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("api/debtors/", DebtorsView.as_view()),
    path("api/reports/monthly/<int:year>/<int:month>/", MonthlyReportView.as_view()),
    path("api-auth/", include("rest_framework.urls")),   # brauzerda login/logout
]