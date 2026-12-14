from datetime import date
from django.test import TestCase
from billing import services
from students.models import Student


class BillingTests(TestCase):
    def setUp(self):
        self.s = Student.objects.create(
            full_name="Ali Valiyev", parent_name="Vali", parent_phone="998901234567",
            joined_at=date(2026, 1, 1))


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


    def _new_student(self, joined):
        return Student.objects.create(
            full_name="Yangi Bola", parent_name="Ota",
            parent_phone="998901112233", joined_at=joined)

    def test_round_to_thousand(self):
        self.assertEqual(services.round_to_thousand(499), 0)
        self.assertEqual(services.round_to_thousand(500), 1000)
        self.assertEqual(services.round_to_thousand(116_129), 116_000)
        self.assertEqual(services.round_to_thousand(116_500), 117_000)

    def test_mid_month_joiner_pays_from_join_date(self):
        new = self._new_student(date(2026, 12, 14))
        services.generate_monthly_charges(date(2026, 12, 1))
        self.assertEqual(new.charges.get().amount, 116_000)

    def test_joined_on_first_day_pays_full_month(self):
        new = self._new_student(date(2026, 12, 1))
        services.generate_monthly_charges(date(2026, 12, 1))
        self.assertEqual(new.charges.get().amount, 200_000)

    def test_not_charged_before_joining(self):
        new = self._new_student(date(2026, 12, 14))
        services.generate_monthly_charges(date(2026, 11, 1))
        self.assertEqual(new.charges.count(), 0)

    def test_next_month_is_full_fee(self):
        new = self._new_student(date(2026, 12, 14))
        services.generate_monthly_charges(date(2026, 12, 1))
        services.generate_monthly_charges(date(2027, 1, 1))
        self.assertEqual(new.charges.get(month=date(2027, 1, 1)).amount, 200_000)