from rest_framework import serializers
from .models import Payment
from .services import register_payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ["id", "student", "amount", "paid_at", "note", "created_at"]
        read_only_fields = ["id", "created_at"]

        def validate_amount(self, value):
            if value <= 0:
                raise serializers.ValidationError("Summa 0 dan katta bo'lishi kerak")
            return value

        def create(self, validated_data):
            # to'g'ridan-to'g'ri Payment.objects.create emas: SMS ham ketishi uchun servis orqali
            return register_payment(**validated_data)