from django import forms
from django.contrib import admin, messages
from django.utils.html import format_html

from .models import Destination, Itinerary, PackageBooking, TourPackage
from .photos import bundled_photo, find_photo


class PlaceForm(forms.ModelForm):
    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image and hasattr(image, 'image'):
            if image.size > 8 * 1024 * 1024:
                raise forms.ValidationError('Choose a photo up to 8 MB.')
            if image.image.format not in {'JPEG', 'PNG', 'WEBP'}:
                raise forms.ValidationError('Choose a JPG, PNG or WebP photo.')
        return image


@admin.register(Destination)
class PlaceAdmin(admin.ModelAdmin):
    form = PlaceForm
    list_display = ('name', 'country', 'image_source')
    list_filter = ('country',)
    search_fields = ('name', 'country')
    readonly_fields = ('preview',)
    fieldsets = (
        ('Place details', {'fields': ('name', 'country', 'description')}),
        ('Photos', {
            'fields': ('image', 'image_url', 'preview'),
            'description': 'Leave both fields blank to look up a photo using the place name and country.',
        }),
    )

    @admin.display(description='Photo source')
    def image_source(self, obj):
        if obj.image:
            return 'Uploaded photo'
        if obj.image_url:
            return 'Manual URL'
        if bundled_photo(obj.name, obj.country):
            return 'Included photo'
        return 'Wikipedia' if obj.automatic_image_url else 'Default photo'

    @admin.display(description='Current photo')
    def preview(self, obj):
        if not obj or not obj.pk:
            return 'Preview available after saving.'
        return format_html(
            '<img src="{}" alt="" style="width:240px;max-width:100%;border-radius:8px"> <p>{}</p>',
            obj.photo_url, self.image_source(obj),
        )

    def save_model(self, request, obj, form, change):
        if {'name', 'country'}.intersection(form.changed_data):
            obj.automatic_image_url = obj.automatic_image_source = ''
        if not (obj.image or obj.image_url or obj.automatic_image_url or bundled_photo(obj.name, obj.country)):
            obj.automatic_image_url, obj.automatic_image_source = find_photo(obj.name, obj.country)
            if not obj.automatic_image_url:
                self.message_user(request, 'No place photo was found. The default photo is in use.', messages.WARNING)
        super().save_model(request, obj, form, change)


@admin.register(TourPackage)
class TourPackageAdmin(admin.ModelAdmin):
    list_display = ('title', 'destination', 'price', 'available_slots', 'featured', 'active')
    list_filter = ('active', 'featured', 'destination__country')
    search_fields = ('title', 'destination__name', 'destination__country')
    autocomplete_fields = ('destination',)


admin.site.register(Itinerary)
admin.site.register(PackageBooking)
