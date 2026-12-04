from django.contrib.admin.apps import AdminConfig


class NorthboundAdminConfig(AdminConfig):
    default_site = 'tpms.admin_site.NorthboundAdminSite'
