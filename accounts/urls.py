from django.urls import path
from .views import get_accounts, create_accounts, deposit, withdraw, transfer, transaction_history, account_balance, mini_statement

urlpatterns = [
    path('',get_accounts),
    path('create/', create_accounts),
    path('deposit/', deposit),
    path('withdraw/', withdraw),
    path('transfer/', transfer),
    path('<str:account_number>/transactions/', transaction_history),
    path('<str:account_number>/balance/', account_balance),
    path('<str:account_number>/mini-statement/', mini_statement),   
]
