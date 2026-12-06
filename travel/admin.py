from django.contrib import admin, messages
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin, StackedInline, TabularInline

from .models import (
    Accommodation,
    Destination,
    Experience,
    Itinerary,
    ItineraryDay,
    MediaAsset,
    Package,
    PackageCategory,
    PackageDeparture,
    PackageGalleryImage,
    ServiceOffering,
    TravelCollection,
    TravelMode,
)


@admin.register(MediaAsset)
class MediaAssetAdmin(ModelAdmin):
    list_display = ("__str__", "provider", "file_id", "cdn_url", "created_at")
    list_filter = ("provider", "created_at")
    search_fields = ("file_id", "cdn_url", "alt_text")
    readonly_fields = ("created_at",)
    fieldsets = (
        (_("Upload"), {"fields": ("uploadcare_image", "alt_text")}),
        (_("CDN reference"), {"fields": ("provider", "file_id", "cdn_url", "width", "height", "created_at")}),
    )

    def save_model(self, request, obj, form, change):
        if obj.uploadcare_image:
            obj.cdn_url = obj.uploadcare_image.cdn_url
            obj.file_id = getattr(obj.uploadcare_image, "uuid", None) or str(obj.uploadcare_image)
        super().save_model(request, obj, form, change)


class PackageGalleryInline(TabularInline):
    model = PackageGalleryImage
    extra = 1
    autocomplete_fields = ("media",)
    fields = ("media", "title", "caption", "location", "captured_at", "display_order", "is_visible")


class PackageDepartureInline(TabularInline):
    model = PackageDeparture
    extra = 1
    fields = ("label", "starts_on", "ends_on", "departure_location", "departure_time", "return_location", "return_time_note", "is_active", "display_order")


@admin.register(Destination)
class DestinationAdmin(ModelAdmin):
    list_display = ("name", "destination_type", "region", "parent", "is_featured", "is_active", "show_in_navigation", "display_order")
    list_filter = ("destination_type", "region", "is_multi_country", "is_featured", "is_active")
    search_fields = ("name", "slug", "description", "meta_title", "meta_description")
    list_editable = ("is_featured", "is_active", "show_in_navigation", "display_order")
    prepopulated_fields = {"slug": ("name",)}
    autocomplete_fields = ("parent", "featured_media", "member_countries")
    fieldsets = (
        (_("Identity"), {"fields": ("name", "slug", "destination_type", "region", "parent")}),
        (_("Geography"), {"fields": ("is_multi_country", "member_countries")}),
        (_("Public content"), {"fields": ("description", "things_to_do", "featured_media", "starting_price")}),
        (_("Visibility"), {"fields": ("display_order", "is_featured", "is_active", "show_in_navigation")}),
        (_("SEO"), {"fields": ("meta_title", "meta_description")}),
    )


@admin.register(TravelCollection)
class TravelCollectionAdmin(ModelAdmin):
    list_display = ("name", "section", "display_order", "is_active", "show_in_navigation")
    list_filter = ("section", "is_active", "show_in_navigation")
    list_editable = ("display_order", "is_active", "show_in_navigation")
    search_fields = ("name", "slug", "description")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(PackageCategory)
class PackageCategoryAdmin(ModelAdmin):
    list_display = ("name", "display_order", "is_active", "show_in_navigation")
    list_filter = ("is_active", "show_in_navigation")
    list_editable = ("display_order", "is_active", "show_in_navigation")
    search_fields = ("name", "slug", "description")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Accommodation)
class AccommodationAdmin(ModelAdmin):
    list_display = ("name", "accommodation_type", "destination", "price_per_room_per_night", "is_featured", "is_active")
    list_filter = ("accommodation_type", "is_featured", "is_active", "destination")
    search_fields = ("name", "slug", "description", "destination__name")
    list_editable = ("is_featured", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    autocomplete_fields = ("destination", "featured_media")


@admin.register(TravelMode)
class TravelModeAdmin(ModelAdmin):
    list_display = ("name", "transport_type", "departure_location", "arrival_location", "price_per_person", "is_active")
    list_filter = ("transport_type", "is_active")
    search_fields = ("name", "departure_location", "arrival_location", "description")
    list_editable = ("price_per_person", "is_active")


@admin.action(description="Publish selected packages")
def publish_packages(modeladmin, request, queryset):
    updated = queryset.filter(status=Package.Status.DRAFT).update(status=Package.Status.PUBLISHED, published_at=timezone.now())
    modeladmin.message_user(request, f"{updated} package(s) published.", messages.SUCCESS)


@admin.action(description="Archive selected packages")
def archive_packages(modeladmin, request, queryset):
    updated = queryset.exclude(status=Package.Status.ARCHIVED).update(status=Package.Status.ARCHIVED)
    modeladmin.message_user(request, f"{updated} package(s) archived.", messages.SUCCESS)


@admin.register(Package)
class PackageAdmin(ModelAdmin):
    list_display = ("name", "main_destination", "category", "region", "duration_days", "adult_price", "status", "is_featured", "home_rank")
    list_filter = ("status", "region", "category", "collections", "is_featured", "lipa_pole_pole")
    search_fields = ("name", "slug", "subtitle", "description", "main_destination__name")
    list_editable = ("status", "is_featured", "home_rank")
    prepopulated_fields = {"slug": ("name",)}
    autocomplete_fields = ("category", "main_destination", "featured_media")
    filter_horizontal = ("categories", "collections", "available_accommodations", "available_travel_modes")
    actions = (publish_packages, archive_packages)
    readonly_fields = ("total_bookings", "total_reviews", "rating", "created_at", "updated_at", "published_at")
    inlines = (PackageGalleryInline, PackageDepartureInline)
    fieldsets = (
        (_("Basics"), {"fields": ("name", "slug", "subtitle", "main_destination", "duration_days", "duration_nights")}),
        (_("Placement"), {"fields": ("region", "category", "categories", "collections")}),
        (_("Media"), {"fields": ("featured_media",)}),
        (_("Public content"), {"fields": ("description", "highlights", "inclusions", "exclusions", "travel_notes", "packing_list_custom")}),
        (_("Pricing"), {"fields": ("price_currency", "adult_price", "child_price", "single_occupancy_supplement", "lipa_pole_pole", "lipa_pole_pole_months")}),
        (_("Available options"), {"fields": ("available_accommodations", "available_travel_modes")}),
        (_("Publishing and SEO"), {"fields": ("status", "is_featured", "home_rank", "meta_title", "meta_description", "meta_keywords", "aeo_summary")}),
        (_("Statistics"), {"fields": ("published_at", "total_bookings", "rating", "total_reviews", "created_at", "updated_at")}),
    )

    def save_model(self, request, obj, form, change):
        if obj.status == Package.Status.PUBLISHED and not obj.published_at:
            obj.published_at = timezone.now()
        super().save_model(request, obj, form, change)


@admin.register(PackageGalleryImage)
class PackageGalleryImageAdmin(ModelAdmin):
    list_display = ("package", "media", "title", "display_order", "is_visible", "created_at")
    list_filter = ("is_visible", "created_at")
    search_fields = ("package__name", "title", "caption", "location")
    list_editable = ("display_order", "is_visible")
    autocomplete_fields = ("package", "media")


@admin.register(PackageDeparture)
class PackageDepartureAdmin(ModelAdmin):
    list_display = ("package", "label", "starts_on", "ends_on", "departure_location", "is_active")
    list_filter = ("is_active", "starts_on", "ends_on")
    search_fields = ("package__name", "label", "departure_location", "return_location")
    autocomplete_fields = ("package",)


class ItineraryDayInline(TabularInline):
    model = ItineraryDay
    extra = 1
    autocomplete_fields = ("destination", "accommodation")
    fields = ("day_number", "date", "title", "theme", "route", "summary", "description", "destination", "accommodation", "breakfast", "lunch", "dinner", "operational_notes")


@admin.register(Itinerary)
class ItineraryAdmin(ModelAdmin):
    list_display = ("title", "package", "day_count")
    search_fields = ("title", "package__name", "overview")
    autocomplete_fields = ("package",)
    inlines = (ItineraryDayInline,)

    @admin.display(description="Days")
    def day_count(self, obj):
        return obj.days.count()


@admin.register(ItineraryDay)
class ItineraryDayAdmin(ModelAdmin):
    list_display = ("itinerary", "day_number", "title", "destination", "accommodation")
    list_filter = ("breakfast", "lunch", "dinner")
    search_fields = ("itinerary__title", "title", "description")
    autocomplete_fields = ("itinerary", "destination", "accommodation")


@admin.register(ServiceOffering)
class ServiceOfferingAdmin(ModelAdmin):
    list_display = ("name", "kind", "display_order", "is_active", "show_in_navigation")
    list_filter = ("kind", "is_active", "show_in_navigation")
    search_fields = ("name", "slug", "description")
    list_editable = ("display_order", "is_active", "show_in_navigation")
    prepopulated_fields = {"slug": ("name",)}
    autocomplete_fields = ("featured_media",)


@admin.register(Experience)
class ExperienceAdmin(ModelAdmin):
    list_display = ("name", "display_order", "is_featured", "is_active")
    list_filter = ("is_featured", "is_active")
    search_fields = ("name", "slug", "description")
    list_editable = ("display_order", "is_featured", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    autocomplete_fields = ("featured_media",)
    filter_horizontal = ("destinations",)
