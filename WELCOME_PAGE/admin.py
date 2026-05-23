from django.contrib import admin
from .models import Contact, UserProfile, Transaction


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'is_resolved', 'created_at')
    list_filter = ('is_resolved', 'created_at')
    search_fields = ('name', 'email')
    readonly_fields = ('created_at',)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'account_number', 'account_type', 'balance', 'phone')
    list_filter = ('account_type', 'gender')
    search_fields = ('user__email', 'account_number', 'phone')
    readonly_fields = ('account_number',)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('profile', 'tx_type', 'amount', 'balance_after', 'created_at')
    list_filter = ('tx_type', 'created_at')
    search_fields = ('profile__user__email', 'description')
    readonly_fields = ('created_at',)
