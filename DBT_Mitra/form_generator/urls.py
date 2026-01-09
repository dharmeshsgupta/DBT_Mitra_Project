from django.urls import path
from . import views

# This app_name is crucial for namespacing
app_name = 'form_generator'

urlpatterns = [
    # We keep the old URL name 'action_guide' for simplicity
    path('generate-form/', views.generate_seeding_form_view, name='action_guide'),

]