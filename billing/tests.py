from datetime import date
from django.test import TestCase
from billing import services
from students.models import Student


class BillingTests(TestCase):
    def setUp(self):
        self.s = Student.objects.create(
            full_name="Ali Valiyev", parent_name="Vali", parent_phone="998901234567")


    def test_charges_are_idempotent(self):
        services.generate_monthly_charges(date(2026, 11, 1))
        services.generate_monthly_charges(date(2026, 11, 20))
        self.assertEqual(self.s.charges.count(), 1)



    def test_partial_payment_leaves_debt(self):
        services.generate_monthly_charges(date(2026, 11, 1))
        services.register_payment(self.s, 150_000, notify=False)
        self.assertEqual(services.get_balance(self.s), -50_000)



    def test_unpaid_since_is_oldest_unpaid_month(self):
        services.generate_monthly_charges(date(2026, 10, 1))
        services.generate_monthly_charges(date(2026, 11, 1))
        services.register_payment(self.s, 200_000, notify=False)
        self.assertEqual(services.unpaid_since(self.s), date(2026, 11, 1))



    def test_debtors_balance_is_correct_with_many_rows(self):
        services.generate_monthly_charges(date(2026, 10, 1))
        services.generate_monthly_charges(date(2026, 11, 1))
        services.register_payment(self.s, 100_000, notify=False)
        services.register_payment(self.s, 50_000, notify=False)
        debtor = services.get_debtors().get(pk=self.s.pk)
        self.assertEqual(debtor.balance, -250_000)
