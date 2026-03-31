from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('api/todos/', include('todos.urls')),
    path('api/projects/', include('todos.project_urls')),
    path('api/ai/', include('ai_agent.urls')),
    # allauth (GitHub OAuth)
    path('accounts/', include('allauth.urls')),
]
