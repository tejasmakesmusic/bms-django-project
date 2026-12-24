from django.contrib import admin
from django.urls import path
from django.views.generic import RedirectView

admin.site.site_header = "Business management"
admin.site.site_title = "Business management"
admin.site.index_title = "Clients, invoices and stock"

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="admin:index")),
    path("admin/", admin.site.urls),
]
