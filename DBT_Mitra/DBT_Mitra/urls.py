"""
URL configuration for DBT_Mitra project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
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

# In DBT_Mitra/urls.py
from django.contrib import admin
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from django.urls import include
from django.conf import settings
from django.views.generic import RedirectView

urlpatterns = [
    # Homepage
    path('admin/', admin.site.urls), # Admin site
    path('', views.index_view, name='index'),
    path('form-generator/', include('form_generator.urls', namespace='form_generator')),
    # Posts app (knowledge hub)
    path('posts/', include('posts.urls')),
    
    # --- Auth Flows ---
    # We use 'login' for the user login
    path('login/', views.user_login_view, name='login'), 
    path('logout/', views.logout_view, name='logout'),
    # Redirect the legacy default auth URL to the project's login path
    path('accounts/login/', RedirectView.as_view(url='/login/')),
    # We use 'partner/login' for the partner login
    path('partner/login/', views.partner_login_view, name='partner_login'), 
    path('partner/signup/', views.partner_signup_view, name='partner_signup'),
    
    # --- Dashboard Flows ---
    # This view will be protected, requiring login
    path('dashboard/', views.user_dashboard_view, name='user_dashboard'),
    # This view will be protected, requiring login AND staff=True
    path('partner/dashboard/', views.partner_dashboard_view, name='sahayak_dashboard'),
    
    # Other pages from your header
    path('about/', views.about_view, name='about'),
    path('knowledge-hub/', views.knowledge_hub_view, name='knowledge_hub'),
    path('faq/', views.faq_view, name='faq'),
    path('faq/like/<int:q_id>/', views.toggle_like, name='toggle_like'),
    path('faq/question/delete/<int:q_id>/', views.delete_question, name='delete_question'),
    path('faq/reply/delete/<int:r_id>/', views.delete_reply, name='delete_reply'),
    path('help/', views.help_view, name='help'),
    path('debug/media/', views.debug_media_view, name='debug_media'),
    path('partner-signup/', views.partner_signup_view, name='partner_signup'),
    path('verify-otp/', views.verify_otp_view, name='verify_otp'),
    # --- API Endpoints ---
    path('api/chat/', views.chat_api_view, name='chat_api'),
    path('api/chat/clear/', views.chat_clear_view, name='chat_clear_api'),
]

# Serve media files in development
if settings.DEBUG:
    from django.conf.urls.static import static
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)