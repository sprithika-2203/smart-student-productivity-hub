"""
URL configuration for student project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from adm import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')),

    path('', views.home, name='home'),
    path('add/', views.add_task, name='add_task'),
    path('update/<int:id>/', views.update_task, name='update_task'),
    path('delete/<int:id>/', views.delete_task, name='delete_task'),
    path('register/', views.register, name='register'),

    path('study/', views.study_list, name='study_list'),

    path('study/add/', views.add_study, name='add_study'),

    path('study/complete/<int:id>/', views.complete_study, name='complete_study'),

    path('study/delete/<int:id>/', views.delete_study, name='delete_study'),
    
    path('notes/', views.notes_list, name='notes_list'),

    path('notes/add/', views.add_note, name='add_note'),

    path('notes/edit/<int:id>/', views.edit_note, name='edit_note'),

    path('notes/delete/<int:id>/', views.delete_note, name='delete_note'),

    path('dashboard/', views.dashboard, name='dashboard'),
]
