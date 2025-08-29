from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("add/", views.add_item, name="add_item"),
    path("accounts/login/", views.login_view, name="login"),
    path("inc/<str:item_id>/", views.increment_item, name="inc_item"),
    path("dec/<str:item_id>/", views.decrement_item, name="dec_item"),
    path("del/<str:item_id>/", views.delete_item, name="delete_item"),
    path("weeks/", views.weeks_list, name="weeks_list"),
    path("weeks/<str:week_key>/", views.week_detail, name="week_detail"),
]