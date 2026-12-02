from django import urls
from django.views import generic


class Map(generic.RedirectView):
    """Old Leaflet map; the modern map on the home page replaced it (Valent 02.12.2026)."""

    permanent = False

    def get_redirect_url(self, *args, **kwargs):
        return urls.reverse('main_page')
