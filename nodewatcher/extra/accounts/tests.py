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
            'phone_number': '091 3000 123',
            'country': 'Croatia',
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

    def test_registration_asks_only_simple_fields(self):
        """Valent 02.12.2026: no attribution, language or default project at registration; phone optional."""
        form = self.client.get('/account/register/').context['form']
        for name in ('attribution', 'language', 'default_project'):
            self.assertNotIn(name, form.fields)
        self.assertFalse(form.fields['phone_number'].required)
        self.assertTrue(form.fields['first_name'].required)
        self.assertTrue(form.fields['last_name'].required)
        self.assertIn('<datalist', str(form['country']))
        self.assertIn('Croatia', str(form['country']))

    def test_register_page_shows_country_suggestions(self):
        """Valent 02.12.2026: typing in Country showed no list; the page itself must carry the datalist."""
        page = self.client.get('/account/register/').content.decode()
        self.assertIn('list="id_country_list"', page)
        self.assertIn('<datalist id="id_country_list">', page)
        self.assertIn('<option value="Croatia">', page)

    def test_profile_keeps_phone_as_written_and_country_by_name(self):
        data = self.post_data()
        data.update({'country': 'hrvatska', 'phone_number': ''})
        response = self.client.post('/account/register/', data)
        self.assertEqual(response.status_code, 302)
        profile = get_user_model().objects.get(username='novikorisnik').profile
        self.assertEqual(profile.country.code, 'HR')
        self.assertEqual(profile.attribution, 'name')
        self.assertEqual(profile.default_project, self.project)

        self.client.post('/account/register/', dict(data, username='drugi', email='drugi@example.org', phone_number='091 3000 123', country='Croatia'))
        profile = get_user_model().objects.get(username='drugi').profile
        self.assertEqual(profile.phone_number, '091 3000 123')
        self.assertEqual(profile.country.code, 'HR')

    def test_unknown_country_is_rejected_with_hint(self):
        data = dict(self.post_data(), country='Atlantida')
        response = self.client.post('/account/register/', data)
        self.assertEqual(response.status_code, 200)
        self.assertIn('country', response.context['form'].errors)


class ModernLoginLogoutTest(TestCase):
    """Valent 02.12.2026: logout goes to the home page; the old-style login page is gone."""

    def setUp(self):
        self.user = get_user_model().objects.create_user('prijava', 'prijava@example.org', PASSWORD)
        self.client = Client()

    def test_login_page_is_modern_and_logs_in(self):
        page = self.client.get('/account/login/').content.decode()
        self.assertIn('register-card', page)
        self.assertNotIn('navbar-static-top', page)
        self.assertIn('href="/account/register/"', page)
        response = self.client.post('/account/login/', {'username': 'prijava', 'password': PASSWORD})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/')

    def test_wrong_password_shows_error_on_same_page(self):
        response = self.client.post('/account/login/', {'username': 'prijava', 'password': 'krivo'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('non-field-errors', response.content.decode())

    def test_logout_goes_home(self):
        self.client.login(username='prijava', password=PASSWORD)
        response = self.client.get('/account/logout/')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/')
