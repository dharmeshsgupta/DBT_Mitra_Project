from django.urls import path
from . import views

urlpatterns = [
    path('', views.knowledge_hub, name='knowledge_hub'),
    path('create/', views.create_post, name='create_post'),
    path('<int:pk>/', views.post_detail, name='post_detail'),
    path('<int:pk>/like/', views.like_post, name='like_post'),
    path('<int:pk>/delete/', views.delete_post, name='delete_post'),
]