from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),

    # 🔥 Home → login redirect
    path('', RedirectView.as_view(url='/login/', permanent=False)),
    path('login/', RedirectView.as_view(url='/accounts/login/', permanent=False)),

    # 🔐 AUTH APP (accounts)
    path('accounts/', include('accounts.urls')),

    # 📦 COMPLAINTS APP
    path('complaints/', include('complaints.urls')),
]