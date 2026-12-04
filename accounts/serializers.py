
from decimal import Decimal

from rest_framework import serializers
from .models import Account, Transaction


class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = '__all__'
        read_only_fields = [
            'id',
            'balance',
            'is_active',
            'created_at',
            'updated_at'
        ]


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = '__all__'
        read_only_fields = [
            'transaction_id',
            'account',
            'transaction_type',
            'amount',
            'remarks',
            'created_at'
        ]


class DepositSerializer(serializers.Serializer):
    account_number = serializers.CharField(max_length=12)
    amount = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        min_value=Decimal('1.00')
    )


class WithdrawSerializer(serializers.Serializer):
    account_number = serializers.CharField(max_length=12)
    amount = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        min_value=Decimal('1.00')
    )


class TransferSerializer(serializers.Serializer):
    sender_account = serializers.CharField(max_length=12)
    receiver_account = serializers.CharField(max_length=12)
    amount = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        min_value=Decimal('1.00')
    )

    def validate(self, data):
        if data['sender_account'] == data['receiver_account']:
            raise serializers.ValidationError(
                "Sender and receiver accounts cannot be the same."
            )

        return data
