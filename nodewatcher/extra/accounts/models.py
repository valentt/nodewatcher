from django import db, dispatch
from django.conf import settings
from django.db import models as django_models
from django.db.models import signals as models_signals
from django.contrib.auth import models as auth_models
from django.template import loader
from django.utils.translation import gettext_lazy as _


from django_countries import fields as country_fields

from nodewatcher.modules.administration.projects import models as projects_models

from . import fields as account_fields


ATTRIBUTION_CHOICES = (
    ('name', _("Use my full name")),
    ('username', _("Use my username")),
    ('nothing', _("Hide me")),
)


class UserProfileAndSettings(django_models.Model):
    """
    This class represents an user profile and settings.
    """

    user = django_models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=django_models.CASCADE, editable=False, primary_key=True, related_name='profile')

    # Fields can be null in the model (so that we can automatically create the profile
    # object as needed), but they are still required when edited through forms.
    # Free text on purpose: people write their number the way they give it out (e.g. "091 300 0000").
    phone_number = django_models.CharField(_('Mobile phone'), max_length=128, blank=True, null=True, help_text=_('Optional. Write it the way you usually give it out, e.g. 091 300 0000. Visible only to network administrators.'))
    country = country_fields.CountryField(_('Country'), blank=True, help_text=_('Start typing and pick your country from the list. It will be public.'))
    # The site is English only for now; the field stays for a future translation.
    language = account_fields.LanguageField(editable=False)
    # Data model calls it "project"; for people it is the country network (the project is always Otvorena mreža).
    default_project = django_models.ForeignKey(projects_models.Project, on_delete=django_models.SET_NULL, default=projects_models.project_default, null=True, verbose_name=_('Default country'), help_text=_('Country network shown first, e.g. Croatia.'))
    attribution = django_models.CharField(_('Show my name publicly'), max_length=8, choices=ATTRIBUTION_CHOICES, default=ATTRIBUTION_CHOICES[0][0], help_text=_('How your name appears next to nodes and contributions you add.'))

    # Account settings form uses this. Registration asks only for personal info (see AccountRegistrationForm).
    registration_fieldsets = (
        (_('Additional personal info'), {
            'fields': ('phone_number', 'country'),
        }),
    )
    fieldsets = registration_fieldsets + (
        (_('Settings'), {
            'fields': ('default_project',),
        }),
        (_('Privacy'), {
            'fields': ('attribution',),
        }),
    )

    class Meta:
        verbose_name = _('user profile and settings')
        verbose_name_plural = _('users profiles and settings')

    def __str__(self):
        return u"profile and settings for %s" % (self.user)

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('AccountsComponent:user_account',)


@dispatch.receiver(models_signals.post_save, sender=settings.AUTH_USER_MODEL, dispatch_uid='create_profile_and_settings')
def create_profile_and_settings(sender, instance, created, **kwargs):
    if not created:
        return

    try:
        # We try to create profile and settings object so that it always exist.
        UserProfileAndSettings.objects.create(user=instance)
    except db.IntegrityError:
        pass


@dispatch.receiver(models_signals.post_save, sender=settings.AUTH_USER_MODEL, dispatch_uid='assign_default_permissions')
def assign_default_permissions(sender, instance, created, **kwargs):
    if not created:
        return

    add_node_permission = auth_models.Permission.objects.get_by_natural_key(codename='add_node', app_label='core', model='node')
    instance.user_permissions.add(add_node_permission)


# NOTE: The old django-registration monkey-patching code was removed as
# django-registration 3.x no longer has RegistrationProfile model.
# Activation email customization should be done through the new API
# (signal handlers or view subclassing) if needed.
