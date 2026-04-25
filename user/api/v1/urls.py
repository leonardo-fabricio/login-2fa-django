from django.urls import path
from .views import login_view, register_view, verify_view

urlpatterns = [
    path("login/", login_view, name="login"),
    path("register/", register_view, name="register"),
    path("verify_code/", verify_view, name="verify_code"),
]
