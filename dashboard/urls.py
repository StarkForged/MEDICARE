from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.index, name='index'),
    path('api/me/', views.me, name='me'),
    path('api/shifts/', views.shifts_list, name='shifts_list'),
    path('api/shifts/post/', views.shift_post, name='shift_post'),
    path('api/shifts/<str:shift_id>/assign/', views.shift_assign, name='shift_assign'),
    path('api/workers/', views.workers_list, name='workers_list'),
    path('api/workers/<str:worker_id>/action/', views.worker_action, name='worker_action'),
    path('api/clients/', views.clients_list, name='clients_list'),
    path('api/hospitals/', views.hospitals_list, name='hospitals_list'),
]