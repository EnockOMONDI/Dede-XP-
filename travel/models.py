from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q
from django.urls import reverse
from pyuploadcare.dj.models import ImageField as UploadcareImageField


class MediaAsset(models.Model):
    """Media record with Uploadcare as the first supported provider."""

    class Provider(models.TextChoices):
        UPLOADCARE = "uploadcare", "Uploadcare"

    provider = models.CharField(max_length=20, choices=Provider.choices, default=Provider.UPLOADCARE)
    file_id = models.CharField(max_length=120, unique=True, null=True, blank=True)
    cdn_url = models.URLField(max_length=500, blank=True)
    uploadcare_image = UploadcareImageField(
        blank=True,
        null=True,
        manual_crop="16:9,4:3,3:2,1:1,4:5,9:16",
        help_text="Upload a Dede image through Uploadcare. The CDN reference is kept for public rendering.",
    )
    alt_text = models.CharField(max_length=255, blank=True)
    width = models.PositiveIntegerField(null=True, blank=True)
    height = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.alt_text or self.file_id or self.cdn_url or "Unassigned media"

    @property
    def public_url(self):
        """Prefer the Uploadcare CDN URL, then retain the provider-neutral URL fallback."""

        if self.uploadcare_image:
            return self.uploadcare_image.cdn_url
        return self.cdn_url


class Destination(models.Model):
    class Type(models.TextChoices):
        COUNTRY = "country", "Country"
        CITY = "city", "City or area"
        PLACE = "place", "Park, beach, or place"
        REGION = "region", "Multi-country region"

    class Region(models.TextChoices):
        AFRICA = "africa", "Africa"
        MIDDLE_EAST = "middle-east", "Middle East"
        ASIA = "asia", "Asia"
        EUROPE = "europe", "Europe"
        INDIAN_OCEAN = "indian-ocean", "Indian Ocean"
        AMERICAS = "americas", "Americas"

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    destination_type = models.CharField(max_length=12, choices=Type.choices, default=Type.PLACE)
    region = models.CharField(max_length=20, choices=Region.choices, default=Region.AFRICA)
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.PROTECT, related_name="children")
    is_multi_country = models.BooleanField(default=False)
    member_countries = models.ManyToManyField("self", blank=True, symmetrical=False, related_name="regional_groups")
    description = models.TextField(blank=True)
    things_to_do = models.JSONField(default=list, blank=True)
    featured_media = models.ForeignKey(MediaAsset, null=True, blank=True, on_delete=models.SET_NULL, related_name="destinations")
    starting_price = models.PositiveIntegerField(null=True, blank=True)
    display_order = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    show_in_navigation = models.BooleanField(default=True)
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "name"]
        constraints = [
            models.CheckConstraint(condition=~Q(parent=F("pk")), name="destination_not_own_parent"),
            models.CheckConstraint(condition=Q(starting_price__isnull=True) | Q(starting_price__gte=0), name="destination_price_nonnegative"),
        ]

    def clean(self):
        if self.parent_id == self.pk:
            raise ValidationError({"parent": "A destination cannot be its own parent."})
        if self.is_multi_country and self.destination_type != self.Type.REGION:
            raise ValidationError({"destination_type": "Multi-country destinations must use the region type."})

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("destination_detail", kwargs={"slug": self.slug})


class TravelCollection(models.Model):
    class Section(models.TextChoices):
        KENYA_SAFARI = "kenya-safari", "Kenya safaris"
        KENYA_COAST = "kenya-coast", "Kenya coast"
        INTERNATIONAL = "international", "International trips"
        DAY_TRIPS = "day-trips", "Day trips"
        EXPERIENCES = "experiences", "Experiences"

    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True)
    section = models.CharField(max_length=20, choices=Section.choices)
    description = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    show_in_navigation = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name


class PackageCategory(models.Model):
    name = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True)
    description = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    show_in_navigation = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name_plural = "Package categories"

    def __str__(self):
        return self.name


class Accommodation(models.Model):
    class Type(models.TextChoices):
        HOTEL = "hotel", "Hotel"
        LODGE = "lodge", "Lodge"
        CAMP = "camp", "Camp"
        RESORT = "resort", "Resort"
        GUESTHOUSE = "guesthouse", "Guest house"

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    accommodation_type = models.CharField(max_length=20, choices=Type.choices, default=Type.HOTEL)
    destination = models.ForeignKey(Destination, on_delete=models.PROTECT, related_name="accommodations")
    address = models.TextField(blank=True)
    description = models.TextField(blank=True)
    featured_media = models.ForeignKey(MediaAsset, null=True, blank=True, on_delete=models.SET_NULL, related_name="accommodations")
    price_per_room_per_night = models.PositiveIntegerField(default=0)
    max_occupancy_per_room = models.PositiveIntegerField(default=2)
    amenities = models.TextField(blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0)
    total_reviews = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class TravelMode(models.Model):
    class Type(models.TextChoices):
        FLIGHT = "flight", "Flight"
        CHARTER = "charter", "Charter flight"
        VEHICLE = "vehicle", "Vehicle"
        TRAIN = "train", "Train"
        BOAT = "boat", "Boat"
        TOUR_VAN = "tour-van", "Tour van"

    name = models.CharField(max_length=200)
    transport_type = models.CharField(max_length=20, choices=Type.choices)
    departure_location = models.CharField(max_length=200)
    arrival_location = models.CharField(max_length=200)
    departure_time = models.TimeField(null=True, blank=True)
    arrival_time = models.TimeField(null=True, blank=True)
    duration_minutes = models.PositiveIntegerField(null=True, blank=True)
    price_per_person = models.PositiveIntegerField(default=0)
    child_discount_percentage = models.PositiveSmallIntegerField(default=0)
    description = models.TextField(blank=True)
    terms_and_conditions = models.TextField(blank=True)
    total_capacity = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["transport_type", "name"]

    def __str__(self):
        return self.name


class Package(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"

    class Currency(models.TextChoices):
        KES = "KES", "Kenyan Shillings (KES)"
        USD = "USD", "US Dollars (USD)"

    class Region(models.TextChoices):
        KENYA_SAFARI = "kenya-safari", "Kenya safaris and bush"
        KENYA_COAST = "kenya-coast", "Kenya coast and beach"
        INTERNATIONAL = "international", "International escapes"
        DAY_TRIPS = "day-trips", "Weekend hikes and day trips"

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    subtitle = models.CharField(max_length=280, blank=True)
    description = models.TextField()
    region = models.CharField(max_length=20, choices=Region.choices, default=Region.KENYA_SAFARI)
    category = models.ForeignKey(PackageCategory, null=True, blank=True, on_delete=models.SET_NULL, related_name="primary_packages")
    categories = models.ManyToManyField(PackageCategory, blank=True, related_name="tagged_packages")
    collections = models.ManyToManyField(TravelCollection, blank=True, related_name="packages")
    main_destination = models.ForeignKey(Destination, on_delete=models.PROTECT, related_name="packages")
    duration_days = models.PositiveIntegerField()
    duration_nights = models.PositiveIntegerField()
    price_currency = models.CharField(max_length=3, choices=Currency.choices, default=Currency.KES)
    adult_price = models.PositiveIntegerField()
    child_price = models.PositiveIntegerField(default=0)
    single_occupancy_supplement = models.PositiveIntegerField(null=True, blank=True)
    lipa_pole_pole = models.BooleanField(default=False)
    lipa_pole_pole_months = models.PositiveIntegerField(default=4)
    highlights = models.TextField(blank=True)
    inclusions = models.TextField(blank=True)
    exclusions = models.TextField(blank=True)
    travel_notes = models.TextField(blank=True)
    packing_list_custom = models.TextField(blank=True)
    featured_media = models.ForeignKey(MediaAsset, null=True, blank=True, on_delete=models.SET_NULL, related_name="featured_packages")
    available_accommodations = models.ManyToManyField(Accommodation, blank=True, related_name="packages")
    available_travel_modes = models.ManyToManyField(TravelMode, blank=True, related_name="packages")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT, db_index=True)
    is_featured = models.BooleanField(default=False)
    home_rank = models.PositiveIntegerField(default=100)
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.CharField(max_length=300, blank=True)
    meta_keywords = models.TextField(blank=True)
    aeo_summary = models.TextField(blank=True)
    total_bookings = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0)
    total_reviews = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["home_rank", "-is_featured", "-published_at", "-created_at"]
        indexes = [
            models.Index(fields=["region", "status"]),
            models.Index(fields=["main_destination", "status"]),
            models.Index(fields=["status", "is_featured", "home_rank"]),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(duration_days__gte=1), name="package_duration_days_positive"),
            models.CheckConstraint(condition=Q(duration_nights__gte=0), name="package_duration_nights_nonnegative"),
            models.CheckConstraint(condition=Q(adult_price__gte=0) & Q(child_price__gte=0), name="package_prices_nonnegative"),
        ]

    def clean(self):
        if self.status == self.Status.PUBLISHED:
            missing = {}
            if not self.category_id:
                missing["category"] = "A published package needs a category."
            if not self.description.strip():
                missing["description"] = "A published package needs a description."
            if missing:
                raise ValidationError(missing)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("package_detail", kwargs={"slug": self.slug})

    @property
    def is_published(self):
        return self.status == self.Status.PUBLISHED

    @property
    def single_occupancy_price(self):
        if self.single_occupancy_supplement is None:
            return None
        return self.adult_price + self.single_occupancy_supplement


class PackageGalleryImage(models.Model):
    package = models.ForeignKey(Package, on_delete=models.CASCADE, related_name="gallery_images")
    media = models.ForeignKey(MediaAsset, on_delete=models.PROTECT, related_name="gallery_images")
    title = models.CharField(max_length=160, blank=True)
    caption = models.TextField(blank=True)
    location = models.CharField(max_length=160, blank=True)
    captured_at = models.DateField(null=True, blank=True)
    display_order = models.PositiveIntegerField(default=100)
    is_visible = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "-captured_at", "-created_at"]
        indexes = [models.Index(fields=["package", "is_visible", "display_order"])]

    def __str__(self):
        return self.title or f"{self.package.name} gallery image"


class PackageDeparture(models.Model):
    package = models.ForeignKey(Package, on_delete=models.CASCADE, related_name="departures")
    label = models.CharField(max_length=160)
    starts_on = models.DateField()
    ends_on = models.DateField()
    departure_location = models.CharField(max_length=160, blank=True)
    departure_time = models.TimeField(null=True, blank=True)
    return_location = models.CharField(max_length=160, blank=True)
    return_time_note = models.CharField(max_length=160, blank=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ["starts_on", "display_order"]
        constraints = [models.CheckConstraint(condition=Q(ends_on__gte=F("starts_on")), name="departure_dates_ordered")]

    def clean(self):
        if self.ends_on < self.starts_on:
            raise ValidationError({"ends_on": "The departure end date cannot be before the start date."})

    def __str__(self):
        return f"{self.package.name} — {self.label}"


class Itinerary(models.Model):
    package = models.OneToOneField(Package, on_delete=models.CASCADE, related_name="itinerary")
    title = models.CharField(max_length=200)
    overview = models.TextField(blank=True)

    def __str__(self):
        return self.title


class ItineraryDay(models.Model):
    itinerary = models.ForeignKey(Itinerary, on_delete=models.CASCADE, related_name="days")
    day_number = models.PositiveIntegerField()
    date = models.DateField(null=True, blank=True)
    theme = models.CharField(max_length=160, blank=True)
    route = models.CharField(max_length=200, blank=True)
    title = models.CharField(max_length=200)
    summary = models.TextField(blank=True)
    main_activities = models.TextField(blank=True)
    optional_activities = models.TextField(blank=True)
    destination = models.ForeignKey(Destination, null=True, blank=True, on_delete=models.PROTECT, related_name="itinerary_days")
    overnight_location = models.CharField(max_length=200, blank=True)
    accommodation = models.ForeignKey(Accommodation, null=True, blank=True, on_delete=models.PROTECT, related_name="itinerary_days")
    breakfast = models.BooleanField(default=False)
    lunch = models.BooleanField(default=False)
    dinner = models.BooleanField(default=False)
    estimated_departure_time = models.TimeField(null=True, blank=True)
    estimated_arrival_time = models.TimeField(null=True, blank=True)
    operational_notes = models.TextField(blank=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["day_number"]
        constraints = [models.UniqueConstraint(fields=["itinerary", "day_number"], name="unique_itinerary_day_number")]

    def __str__(self):
        return f"Day {self.day_number}: {self.title}"


class ServiceOffering(models.Model):
    class Kind(models.TextChoices):
        MICE = "mice", "MICE and corporate travel"
        STUDENT = "student", "Student travel"
        SUPPORT = "support", "Travel support"
        TRAVEL_AGENT = "travel-agent", "Travel-agent partnership"
        GENERAL = "general", "General service"

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.GENERAL)
    subtitle = models.CharField(max_length=280, blank=True)
    description = models.TextField()
    details = models.TextField(blank=True)
    featured_media = models.ForeignKey(MediaAsset, null=True, blank=True, on_delete=models.SET_NULL, related_name="service_offerings")
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    show_in_navigation = models.BooleanField(default=True)
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name


class Experience(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    subtitle = models.CharField(max_length=280, blank=True)
    description = models.TextField()
    featured_media = models.ForeignKey(MediaAsset, null=True, blank=True, on_delete=models.SET_NULL, related_name="experiences")
    destinations = models.ManyToManyField(Destination, blank=True, related_name="experiences")
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name
