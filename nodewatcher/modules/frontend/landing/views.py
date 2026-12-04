from django.views import generic

from nodewatcher.modules.frontend.list import views as list_views


class LandingPage(generic.TemplateView):
    template_name = 'landing/index.html'

    def get_context_data(self, **kwargs):
        from nodewatcher.core import models as core_models

        context = super(LandingPage, self).get_context_data(**kwargs)
        # Valent 04.12.2026: demo network only while there is not a single real node.
        context['demo_available'] = not core_models.Node.objects.exists()
        return context


class OldHomepage(list_views.NodesList):
    """Old homepage showing the node list for comparison."""
    pass
