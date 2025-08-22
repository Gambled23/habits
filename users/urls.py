from django.urls import path

from . import views

urlpatterns = [
    path("register", views.register, name="register"),
    path("login", views.login_xd, name="login"),
    path("logout", views.logout_xd, name="logout"),
]