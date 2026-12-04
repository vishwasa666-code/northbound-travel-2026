from django.contrib import admin
from .models import VisaRequirement, VisaApplication, VisaDocument, VisaStatusHistory
admin.site.register(VisaRequirement)
admin.site.register(VisaApplication)
admin.site.register(VisaDocument)
admin.site.register(VisaStatusHistory)
