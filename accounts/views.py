from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Account, Transaction
from .serializers import (AccountSerializer, TransactionSerializer, DepositSerializer, WithdrawSerializer, TransferSerializer)
from django.db import transaction

@api_view(['GET'])
def get_accounts(req):
    accounts=Account.objects.all()
    ser=AccountSerializer(accounts, many=True)
    return Response(ser.data)

@api_view(['POST'])
def create_accounts(req):
    ser=AccountSerializer(data=req.data)
    if ser.is_valid():
        ser.save()
        return Response(ser.data)
    return Response(ser.errors, status = 400)

@api_view(['POST'])
def deposit(request):
    serializer = DepositSerializer(data = request.data)
    
    if serializer.is_valid():
        account_number = serializer.validated_data['account_number']
        amount = serializer.validated_data['amount']
       
        try: 
            account = Account.objects.get(account_number=account_number)
        except Account.DoesNotExist:
                    return Response({'error': 'Account not found!'}, status =404)
        
        with transaction.atomic():        
            account.balance+=amount
            account.save()
                
            Transaction.objects.create(
                account = account,
                transaction_type = 'Deposit',
                amount = amount,
                remarks = 'Self - Deposit'
            )
        
        return Response(
            {
                'message':'Deposit Successful',
                'new_balance':account.balance
            }
        )
    return Response(serializer.errors, status = 400)


@api_view(['POST'])
def withdraw(request):
    serializer = WithdrawSerializer(data = request.data)
    
    if serializer.is_valid():
        account_number = serializer.validated_data['account_number']
        amount = serializer.validated_data['amount']

        try:
            account = Account.objects.get(account_number=account_number)
        except Account.DoesNotExist:
            return Response({'error':'Account does not exists!'}, status = 404)
        
        if account.balance >= amount:
            with transaction.atomic():
                account.balance -= amount
                account.save()
                
                Transaction.objects.create(
                    account = account,
                    transaction_type = 'Withdrawal',
                    amount = amount,
                    remarks = 'Withdraw'
                )
            
                return Response({
                    "message": "Withdrawal successful!",
                    "new_balance" : account.balance
                })
                
        else:
            return Response(
                {"error":"Insufficient Balance"}, status = 400
            )
    return Response(serializer.errors, status = 400)
    

@api_view(['POST'])
def transfer(request):
    serializer = TransferSerializer(data = request.data)
    
    if serializer.is_valid():
        with transaction.atomic():
            sender_account = serializer.validated_data['sender_account']
            receiver_account = serializer.validated_data['receiver_account']
            amount = serializer.validated_data['amount']

            try:
                sender=Account.objects.get(account_number = sender_account)
            except Account.DoesNotExist:
                return Response({
                    'error':"Sender account not found!"}, status = 404
                )
            
            try:
                receiver= Account.objects.get(account_number = receiver_account)
            except Account.DoesNotExist:
                return Response({
                    'error':"Receiver's account not found"}, status = 404)
                
            if sender.account_number == receiver.account_number:
                return Response ({
                    'message': 'Self Transfer not applicable!'}, status = 400
                )
                
            if sender.balance>=amount:
                receiver.balance+=amount
                sender.balance -=amount
                sender.save()
                receiver.save()
                
                Transaction.objects.create(
                    account = sender,
                    transaction_type =  'Transfer_out',
                    amount = amount,
                    remarks = f'transferred to {receiver.account_number}'
                )
                
                Transaction.objects.create(
                    account = receiver,
                    transaction_type = 'Transfer_in',
                    amount = amount,
                    remarks = f'transferred from {sender.account_number}'
                )
                
                return Response({'message':'Transfer Successful!',
                                'balance':sender.balance})
            else:
                return Response({'message':'Insufficient Balance!!'}, status = 400)
    else:
        return Response(serializer.errors, status = 400)
    
    
@api_view(['GET'])
def transaction_history(request, account_number):
    try:
        account = Account.objects.get(
            account_number=account_number
        )
    except Account.DoesNotExist:
        return Response({'error':'Account Not Found!'}, status = 404)
    
    transactions= Transaction.objects.filter(account = account).order_by('-created_at')
    serializer = TransactionSerializer(transactions, many = True)
    
    return Response ({'account_number':account.account_number,
                      'transactions':serializer.data})   

@api_view(['GET'])    
def account_balance(request, account_number):
    try:
        account = Account.objects.get(account_number=account_number)
    except Account.DoesNotExist:
        return Response({
            'error':'Account Not Found!'
        }, status = 404)
        
    return Response(
        {'account_number':account.account_number,
         'balance':account.balance}
    )
    
@api_view(['GET'])
def mini_statement(request, account_number):
    try:
        account = Account.objects.get(account_number=account_number)
    except Account.DoesNotExist:
        return Response({
            'error':'Account Not Found',
        }, status=404)
        
    transactions = Transaction.objects.filter(account = account).order_by('-created_at')[:10]
    serializer = TransactionSerializer(transactions, many = True)
    
    return Response(
        {'account_number': account.account_number,
         'current_balance': account.balance,
         'last_10_transactions': serializer.data}
    )