from django.contrib import admin
from .models import UserProfile, Traveller, Payment
admin.site.register(UserProfile)
admin.site.register(Traveller)
admin.site.register(Payment)

from .models import PrivacyRequest
admin.site.register(PrivacyRequest)

from .models import Wishlist, Feedback, AuditEvent
admin.site.register(Wishlist)
admin.site.register(Feedback)
@admin.register(AuditEvent)
class AuditAdmin(admin.ModelAdmin):
    list_display = ('actor','department','record_id','action','created_at')
    readonly_fields = ('actor','department','record_id','action','created_at')
    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
    def has_delete_permission(self, request, obj=None): return False
