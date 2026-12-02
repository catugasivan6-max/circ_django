from django.urls import path
from . import views

urlpatterns = [
    path('', views.student_list, name='student_list'),
    path('add/', views.student_form, name='student_add'),
    path('<int:pk>/edit/', views.student_form, name='student_edit'),
    path('<int:pk>/delete/', views.student_delete, name='student_delete'),
    path('teachers/', views.teacher_list, name='teacher_list'),
    path('teachers/add/', views.teacher_form, name='teacher_add'),
    path('teachers/<int:pk>/edit/', views.teacher_form, name='teacher_edit'),
    path('teachers/<int:pk>/delete/', views.teacher_delete, name='teacher_delete'),
]
