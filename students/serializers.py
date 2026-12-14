from rest_framework import serializers
from .models import Student
from .utils import normalize_phone


class StudentSerializer(serializers.ModelSerializer):
    parent_phone = serializers.CharField(max_length=20)
    balance = serializers.IntegerField(read_only=True)  # annotatsiyadan keladi

    class Meta:
        model = Student
        fields = ["id", "full_name", "parent_name", "parent_phone", "monthly_fee",
                  "group_name", "joined_at", "is_active", "balance"]

    def validate_parent_phone(self, value):
        phone = normalize_phone(value)
        if phone is None:
            raise serializers.ValidationError("Telefon noto'g'ri. Masalan: 998901234567")
        return phone
