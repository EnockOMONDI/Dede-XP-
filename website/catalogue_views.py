from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from travel.models import Destination, Experience, Package, PackageCategory, TravelCollection


def published_packages():
    return (
        Package.objects.filter(status=Package.Status.PUBLISHED)
        .select_related("main_destination", "category", "featured_media")
        .prefetch_related("collections", "categories")
    )


def _destination_branch(destination):
    ids = [destination.pk]
    children = list(destination.children.filter(is_active=True))
    while children:
        ids.extend(child.pk for child in children)
        children = list(Destination.objects.filter(parent__in=children, is_active=True))
    return ids


def _package_context(request, packages, *, title, eyebrow, description, selected_collection=None, selected_destination=None):
    paginator = Paginator(packages.order_by("home_rank", "-is_featured", "name"), 12)
    page_obj = paginator.get_page(request.GET.get("page"))
    return {
        "packages": page_obj.object_list,
        "page_obj": page_obj,
        "page_title": title,
        "eyebrow": eyebrow,
        "description": description,
        "collections": TravelCollection.objects.filter(is_active=True),
        "categories": PackageCategory.objects.filter(is_active=True),
        "selected_collection": selected_collection,
        "selected_destination": selected_destination,
        "query": request.GET.get("q", "").strip(),
    }


def package_list(request):
    packages = published_packages()
    selected_collection = None
    selected_destination = None

    collection_slug = request.GET.get("collection", "").strip()
    if collection_slug:
        selected_collection = get_object_or_404(TravelCollection, slug=collection_slug, is_active=True)
        packages = packages.filter(collections=selected_collection)

    category_slug = request.GET.get("category", "").strip()
    if category_slug:
        packages = packages.filter(Q(category__slug=category_slug) | Q(categories__slug=category_slug)).distinct()

    destination_slug = request.GET.get("destination", "").strip()
    if destination_slug:
        selected_destination = get_object_or_404(Destination, slug=destination_slug, is_active=True)
        packages = packages.filter(main_destination_id__in=_destination_branch(selected_destination))

    query = request.GET.get("q", "").strip()
    if query:
        packages = packages.filter(
            Q(name__icontains=query)
            | Q(subtitle__icontains=query)
            | Q(description__icontains=query)
            | Q(main_destination__name__icontains=query)
        ).distinct()

    return render(
        request,
        "website/catalogue_list.html",
        _package_context(
            request,
            packages,
            title="Packages and journeys",
            eyebrow="THE Dede CATALOGUE",
            description="Browse published journeys, safaris, getaways, and international trips shaped around how you want to travel.",
            selected_collection=selected_collection,
            selected_destination=selected_destination,
        ),
    )


def collection_detail(request, slug):
    collection = get_object_or_404(TravelCollection, slug=slug, is_active=True)
    return render(
        request,
        "website/catalogue_list.html",
        _package_context(
            request,
            published_packages().filter(collections=collection),
            title=collection.name,
            eyebrow=collection.get_section_display().upper(),
            description=collection.description or "Explore journeys in this Dede collection.",
            selected_collection=collection,
        ),
    )


def package_detail(request, slug):
    package = get_object_or_404(published_packages().prefetch_related("gallery_images__media", "departures", "available_accommodations", "available_travel_modes"), slug=slug)
    itinerary = getattr(package, "itinerary", None)
    days = itinerary.days.select_related("destination", "accommodation").all() if itinerary else []
    return render(request, "website/package_detail.html", {"package": package, "itinerary": itinerary, "itinerary_days": days})


def package_gallery(request, slug):
    package = get_object_or_404(published_packages(), slug=slug)
    gallery = package.gallery_images.filter(is_visible=True).select_related("media")
    return render(request, "website/package_gallery.html", {"package": package, "gallery": gallery})


def destinations(request):
    destinations = Destination.objects.filter(is_active=True, parent__isnull=True).select_related("featured_media").prefetch_related("children")
    return render(request, "website/destination_list.html", {"destinations": destinations})


def destination_detail(request, slug):
    destination = get_object_or_404(Destination.objects.select_related("featured_media"), slug=slug, is_active=True)
    packages = published_packages().filter(main_destination_id__in=_destination_branch(destination))
    children = destination.children.filter(is_active=True).select_related("featured_media")
    return render(
        request,
        "website/destination_detail.html",
        {"destination": destination, "children": children, "packages": packages[:12]},
    )


def tours_safaris(request):
    packages = published_packages().filter(region__in=[Package.Region.KENYA_SAFARI, Package.Region.KENYA_COAST, Package.Region.DAY_TRIPS])
    return render(
        request,
        "website/catalogue_list.html",
        _package_context(
            request,
            packages,
            title="Tours and safaris",
            eyebrow="TOURS & SAFARIS",
            description="Discover wildlife, culture, conservation, landscapes, and the people who make Kenya unforgettable.",
        ),
    )


def international_trips(request):
    packages = published_packages().filter(region=Package.Region.INTERNATIONAL)
    return render(
        request,
        "website/catalogue_list.html",
        _package_context(
            request,
            packages,
            title="International trips",
            eyebrow="INTERNATIONAL TRIPS",
            description="Curated travel beyond Kenya, with Dede support from the first conversation to the final itinerary.",
        ),
    )


def experiences(request):
    experiences = Experience.objects.filter(is_active=True).prefetch_related("destinations", "featured_media")
    return render(request, "website/experiences.html", {"experiences": experiences})
