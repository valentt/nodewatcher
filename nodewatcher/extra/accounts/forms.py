from django.conf import settings
import html

from django import forms as django_forms
from django.utils import safestring
from django_countries import countries
from django.forms import forms, models as forms_models
from django.contrib.admin import utils as admin_utils
from django.contrib import auth
from django.contrib.auth import admin as auth_admin, forms as auth_forms
from django.utils.translation import gettext_lazy as _

from nodewatcher.modules.frontend.setup import forms as setup_forms

from . import metaforms, models

# Fieldsets of fields we use both in admin and registration for the user object creation.
# Django 5.1+ UserAdmin.add_fieldsets includes 'usable_password' field which requires
# UserCreationForm to have that field defined. Our AdminUserCreationForm subclass doesn't
# expose it (we don't need password-less user creation in nodewatcher), so strip the field
# from the fieldsets to avoid FieldError at form class creation.
# (Sara DQ-066 13.09.2026 nodewatcher deploy blocker.)
def _strip_usable_password(fieldsets):
    stripped = []
    for name, opts in fieldsets:
        new_opts = dict(opts)
        new_opts['fields'] = tuple(f for f in opts.get('fields', ()) if f != 'usable_password')
        stripped.append((name, new_opts))
    return stripped

user_add_fieldsets = _strip_usable_password(list(auth_admin.UserAdmin.add_fieldsets))
# UserAdmin.fieldsets[1] contains first name, last name and e-mail address.
user_add_fieldsets.append(auth_admin.UserAdmin.fieldsets[1])

# Fieldsets of fields we use in registration for the user object modification.
# UserAdmin.fieldsets[1] contains first name, last name and e-mail address.
user_change_fieldsets = [auth_admin.UserAdmin.fieldsets[1]]


def alter_user_form_fields(form):
    """
    This function marks first name, last name and e-mail address fields as required in the given form. It validates
    hostname existence of the e-mail address and sets minimal length on the username field. It also adds some help texts
    to fields.
    """

    setup_forms.alter_creation_form(form)

    # We add in a form field as it is too late to add in model field.
    form.fields['email'].help_text = _("Carefully enter your e-mail address as it will be used for account activation. It will be visible to other registered users.")
    form.fields['first_name'].help_text = _("By default used for attribution. You can hide it to be visible only to network administrators in privacy section bellow.")
    form.fields['last_name'].help_text = form.fields['first_name'].help_text

    # We want those fields to be required (`UserCreationForm.Meta.fields` is made from `user_add_fieldsets`).
    # `user_add_fieldsets` defines which fields we want at user creation.
    for field in AdminUserCreationForm.Meta.fields:
        # We check so that function works also on the user change form.
        if field in form.fields:
            form.fields[field].required = True


class ValidateUsernameMixin(object):
    def clean_username(self):
        # Check for username existence in a case-insensitive manner.

        UserModel = auth.get_user_model()
        username = self.cleaned_data.get('username', None)
        if username is None:
            username = self.cleaned_data.get(UserModel.USERNAME_FIELD)

        # There was no change to the usernaem made.
        if self.instance and self.instance.username == username:
            return username

        # Username was changed, check if it maybe already exists.
        if UserModel._default_manager.filter(**{('%s__iexact' % UserModel.USERNAME_FIELD): username}).exists():
            raise forms.ValidationError(_("A user with that username already exists."))

        return username


class AdminUserCreationForm(ValidateUsernameMixin, auth_forms.UserCreationForm):
    """
    This class defines creation form for `django.contrib.auth.models.User` objects for admin interface.

    It adds first name, last name and e-mail address fields and marks them as required. It validates hostname part
    of the e-mail address and sets minimal length on username and password fields.
    """

    # Admin interface does not use our form-level `fieldsets`.

    class Meta(auth_forms.UserCreationForm.Meta):
        # Both admin and registration user object creation forms share the same fields.
        fields = admin_utils.flatten_fieldsets(user_add_fieldsets)

    def __init__(self, *args, **kwargs):
        super(AdminUserCreationForm, self).__init__(*args, **kwargs)

        alter_user_form_fields(self)
        setup_forms.check_password_length(self)


class UserCreationForm(AdminUserCreationForm):
    """
    This class defines creation form for `django.contrib.auth.models.User` objects.
    """

    error_css_class = 'error'
    required_css_class = 'required'
    fieldsets = user_add_fieldsets


class AdminUserChangeForm(ValidateUsernameMixin, auth_forms.UserChangeForm):
    """
    This class defines change form for `django.contrib.auth.models.User` objects for admin interface.

    It marks first name, last name and e-mail address fields as required. It validates hostname part of the e-mail
    address and sets minimal length on the username field.
    """

    # For user object modification we leave things as they are for admin.

    def __init__(self, *args, **kwargs):
        super(AdminUserChangeForm, self).__init__(*args, **kwargs)

        # Making sure we use the same validation on all forms.
        alter_user_form_fields(self)


class UserChangeForm(AdminUserChangeForm):
    """
    This class defines change form for `django.contrib.auth.models.User` objects with fields limited only to first name,
    last name and e-mail address.
    """

    error_css_class = 'error'
    required_css_class = 'required'
    fieldsets = user_change_fieldsets

    # Removing parent field.
    password = None

    def __init__(self, *args, **kwargs):
        super(UserChangeForm, self).__init__(*args, **kwargs)

        self.fields['email'].help_text = _("If you change your e-mail address you will have to activate your account again so carefully enter it. It will be visible to other registered users.")

    class Meta(AdminUserChangeForm.Meta):
        # For registration user modification we use our set of fields.
        fields = admin_utils.flatten_fieldsets(user_change_fieldsets)


class UserProfileAndSettingsChangeForm(forms_models.ModelForm):
    """
    This class defines change form for `nodewatcher.extra.accounts.models.UserProfileAndSettings` objects.
    """

    error_css_class = 'error'
    required_css_class = 'required'

    class Meta:
        model = models.UserProfileAndSettings
        fields = forms_models.ALL_FIELDS


class CountryDatalistInput(django_forms.TextInput):
    """
    Text input with a <datalist> of all countries: the browser suggests countries as the user types.
    """

    def render(self, name, value, attrs=None, renderer=None):
        list_id = 'id_%s_list' % name
        attrs = dict(attrs or {}, list=list_id, autocomplete='off')
        if value in countries:
            value = countries.name(value)
        options = ''.join('<option value="%s"></option>' % html.escape(str(country_name)) for _code, country_name in countries)
        return safestring.mark_safe('%s<datalist id="%s">%s</datalist>' % (super(CountryDatalistInput, self).render(name, value, attrs, renderer), list_id, options))


class CountryNameField(django_forms.CharField):
    """
    Accepts a country by English name (any case), common local name or ISO code; stores the ISO code.
    """

    widget = CountryDatalistInput
    ALIASES = {'hrvatska': 'HR', 'slovenija': 'SI', 'deutschland': 'DE', 'österreich': 'AT', 'srbija': 'RS', 'bosna i hercegovina': 'BA', 'crna gora': 'ME', 'magyarország': 'HU', 'italia': 'IT'}

    def to_python(self, value):
        value = (super(CountryNameField, self).to_python(value) or '').strip()
        if not value:
            return ''
        lowered = value.lower()
        if lowered in self.ALIASES:
            return self.ALIASES[lowered]
        for code, country_name in countries:
            if lowered in (code.lower(), str(country_name).lower()):
                return code
        raise django_forms.ValidationError(_('Please pick your country from the list.'))


class FriendlyProfileFieldsMixin(object):
    """
    Country with suggestions while typing, mobile phone as free optional text.
    """

    def __init__(self, *args, **kwargs):
        super(FriendlyProfileFieldsMixin, self).__init__(*args, **kwargs)
        if 'country' in self.fields:
            model_field = models.UserProfileAndSettings._meta.get_field('country')
            self.fields['country'] = CountryNameField(label=model_field.verbose_name, help_text=model_field.help_text, required=False)
        if 'phone_number' in self.fields:
            self.fields['phone_number'].required = False


class AccountRegistrationForm(FriendlyProfileFieldsMixin, metaforms.FieldsetsFormMixin, metaforms.ParentsIncludedModelFormMixin, UserCreationForm, UserProfileAndSettingsChangeForm, metaclass=metaforms.ParentsIncludedModelFormMetaclass):
    """
    This class defines combined form for `django.contrib.auth.models.User` and `nodewatcher.extra.accounts.models.UserProfileAndSettings` objects.
    It is used for user registration: name, e-mail, password, optional mobile phone and country. Default country
    and public name settings get their defaults and can be changed later in account settings.
    """

    error_css_class = 'error'
    required_css_class = 'required'
    fieldsets = UserCreationForm.fieldsets + list(UserProfileAndSettingsChangeForm.Meta.model.registration_fieldsets)

    def __init__(self, *args, **kwargs):
        super(AccountRegistrationForm, self).__init__(*args, **kwargs)
        # Not asked at registration; model defaults apply (default country network, show full name).
        for name in ('default_project', 'attribution', 'language'):
            self.fields.pop(name, None)
        self.fields['first_name'].help_text = ''
        self.fields['last_name'].help_text = ''
        # The registration template renders extra fields as their own widgets; give them the page style.
        for field in self.fields.values():
            if getattr(field.widget, 'input_type', None) != 'checkbox':
                field.widget.attrs.setdefault('class', 'form-input')

    def save(self, commit=True):
        user, profile = super(AccountRegistrationForm, self).save(False)

        # We ignore `commit` argument because we have to save `user` to be able to set `profile`'s reference.
        user.save()
        profile.user = user
        profile.save()

        return user


class AuthenticationForm(auth_forms.AuthenticationForm):
    """
    This class adds CSS classes to `django.contrib.auth.forms.AuthenticationForm` form.
    """

    error_css_class = 'error'
    required_css_class = 'required'
    error_messages = dict(auth_forms.AuthenticationForm.error_messages, invalid_login=_("Please enter a correct username and password. Note that password is case-sensitive."))


class PasswordResetForm(auth_forms.PasswordResetForm):
    """
    This class adds CSS classes to `django.contrib.auth.forms.PasswordResetForm` form.
    """

    error_css_class = 'error'
    required_css_class = 'required'

    def save(self, **kwargs):
        # We are trying to use setting everywhere and not `request.is_secure()`.
        kwargs['use_https'] = getattr(settings, 'USE_HTTPS', False)

        return super(PasswordResetForm, self).save(**kwargs)


class SetPasswordForm(auth_forms.SetPasswordForm):
    """
    This class adds CSS classes to `django.contrib.auth.forms.SetPasswordForm` form.
    It sets minimal length and help text on password field.
    """

    error_css_class = 'error'
    required_css_class = 'required'

    def __init__(self, *args, **kwargs):
        super(SetPasswordForm, self).__init__(*args, **kwargs)

        setup_forms.check_password_length(self)


class PasswordChangeForm(auth_forms.PasswordChangeForm):
    """
    This class adds CSS classes to `django.contrib.auth.forms.PasswordChangeForm` form.
    It sets minimal length and help text on password field.
    """

    error_css_class = 'error'
    required_css_class = 'required'

    def __init__(self, *args, **kwargs):
        super(PasswordChangeForm, self).__init__(*args, **kwargs)

        setup_forms.check_password_length(self)

# TODO: Probably not needed anymore in Django 1.9.
#       See: https://github.com/django/django/commit/28986da4ca167ae257abcaf7caea230eca2bcd80
PasswordChangeForm.base_fields = auth_forms.PasswordChangeForm.base_fields


class AccountChangeForm(FriendlyProfileFieldsMixin, metaforms.FieldsetsFormMixin, metaforms.ParentsIncludedModelFormMixin, UserChangeForm, UserProfileAndSettingsChangeForm, metaclass=metaforms.ParentsIncludedModelFormMetaclass):
    """
    This class defines combined change form for `django.contrib.auth.models.User` and `nodewatcher.extra.accounts.models.UserProfileAndSettings` objects.
    """

    error_css_class = 'error'
    required_css_class = 'required'
    fieldsets = UserChangeForm.fieldsets + list(UserProfileAndSettingsChangeForm.Meta.model.fieldsets)
