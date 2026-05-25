from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('catalog/', views.catalog, name='catalog'),
    path('car/<int:car_id>/', views.car_detail, name='car_detail'),
    path('statistics/', views.statistics, name='statistics'),
    # Секретные ссылки
    path('secret/<str:token>/', views.secret_link_router, name='secret_link'),
]
