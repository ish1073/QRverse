"""
URL configuration for QRVerse project.
Main URL routing file that includes all app URLs.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin

# Home view that redirects authenticated users to dashboard
class HomeView(LoginRequiredMixin, TemplateView):
    template_name = 'home.html'
    login_url = 'accounts:login'
    
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return super().dispatch(request, *args, **kwargs)
        # Show home page for unauthenticated users
        return TemplateView.dispatch(self, request, *args, **kwargs)

urlpatterns = [
    # Admin site
    path('admin/', admin.site.urls),
    
    # App URLs
    path('accounts/', include('accounts.urls')),
    path('events/', include('events.urls')),
    path('attendance/', include('attendance.urls')),
    path('notifications/', include('notifications.urls')),
    path('feedback/', include('feedback.urls')),
    path('emails/', include('emails.urls')),
    
    # Welcome page - stunning landing page for unauthenticated users
    path('', TemplateView.as_view(template_name='welcome.html'), name='welcome'),
    
    # Home page - features page for authenticated users
    path('home/', TemplateView.as_view(template_name='home.html'), name='home'),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
