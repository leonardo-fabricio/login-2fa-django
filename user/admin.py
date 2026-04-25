from django.contrib import admin
from .models import CustomUser, TwoFactorCode


class CustomUserAdmin(admin.ModelAdmin):
    list_display = ["name", "email"]

class TwoFactorCodeAdmin(admin.ModelAdmin):
    list_display = ["user", "created_at"]


admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(TwoFactorCode, TwoFactorCodeAdmin)
