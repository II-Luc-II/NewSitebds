from django.urls import path
from yourproject import views

urlpatterns = [
    path('your-project', views.your_project, name='your-project'),
    path('page-success', views.page_success, name='page-success'),
]