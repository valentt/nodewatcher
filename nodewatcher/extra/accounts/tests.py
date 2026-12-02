from django.contrib.auth import get_user_model
from django.core import mail
from django.test import Client, TestCase, override_settings

PASSWORD = 'Registracija-test-12345'


@override_settings(REGISTRATION_OPEN=True, EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class AccountRegistrationTest(TestCase):
    """
    Create account at /account/register/: form renders, POST creates an inactive user,
    sends the activation e-mail and redirects to the "registration complete" page;
    the activation link then activates the account.
    """

    def setUp(self):
        from nodewatcher.modules.administration.projects import models as projects_models
        self.project = projects_models.Project.objects.create(name='Demo', is_default=True)
        self.client = Client(raise_request_exception=True)

    def post_data(self):
        response = self.client.get('/account/register/')
        self.assertEqual(response.status_code, 200)
        form = response.context['form']
        data = {}
        for name, field in form.fields.items():
            value = form.initial.get(name, field.initial)
            if callable(value):
                value = value()
            if value is None:
                continue
            if isinstance(value, bool):
                if value:
                    data[name] = 'on'
                continue
            if hasattr(value, 'pk'):
                value = value.pk
            data[name] = value
        data.update({
            'username': 'novikorisnik',
            'email': 'novikorisnik@example.org',
            'password1': PASSWORD,
            'password2': PASSWORD,
            'first_name': 'Novi',
            'last_name': 'Korisnik',
            'phone_number': '+385912345678',
            'default_project': self.project.pk,
        })
        return data

    def test_register_and_activate(self):
        response = self.client.post('/account/register/', self.post_data())
        form = response.context['form'] if response.context and 'form' in response.context else None
        self.assertEqual(response.status_code, 302, form.errors if form is not None else response.content[:500])
        self.assertEqual(response['Location'], '/account/register/complete/')

        user = get_user_model().objects.get(username='novikorisnik')
        self.assertFalse(user.is_active)
        self.assertEqual(len(mail.outbox), 1)

        link = [w for w in mail.outbox[0].body.split() if '/account/activate/' in w]
        self.assertTrue(link, mail.outbox[0].body)
        path = link[0][link[0].index('/account/activate/'):]
        response = self.client.get(path)
        self.assertEqual(response.status_code, 302)
        user.refresh_from_db()
        self.assertTrue(user.is_active)
