from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings

HOST = 'nodes.example.org'
PASSWORD = 'Proxy-test-12345'


@override_settings(ALLOWED_HOSTS=[HOST], SECURE_SSL_REDIRECT=False)
class AdminBehindHttpsProxyTest(TestCase):
    """
    Admin login and admin index behind a reverse proxy that terminates HTTPS
    (Caddy sends X-Forwarded-Proto: https, the browser sends an https Origin).
    """

    def setUp(self):
        get_user_model().objects.create_superuser('proxyadmin', 'proxyadmin@example.org', PASSWORD)
        self.client = Client(enforce_csrf_checks=True, HTTP_HOST=HOST, HTTP_X_FORWARDED_PROTO='https')

    def login(self):
        self.client.get('/admin/login/')
        token = self.client.cookies['csrftoken'].value
        return self.client.post(
            '/admin/login/?next=/admin/',
            {'username': 'proxyadmin', 'password': PASSWORD, 'csrfmiddlewaretoken': token, 'next': '/admin/'},
            HTTP_ORIGIN='https://' + HOST,
            HTTP_REFERER='https://%s/admin/login/' % HOST,
        )

    @override_settings(SECURE_PROXY_SSL_HEADER=None, CSRF_TRUSTED_ORIGINS=[], CSRF_COOKIE_SECURE=False)
    def test_login_rejected_without_proxy_settings(self):
        self.assertEqual(self.login().status_code, 403)

    @override_settings(SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO', 'https'))
    def test_login_with_proxy_ssl_header(self):
        response = self.login()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/admin/')

    @override_settings(SECURE_PROXY_SSL_HEADER=None, CSRF_TRUSTED_ORIGINS=['https://' + HOST], CSRF_COOKIE_SECURE=False)
    def test_login_with_trusted_origin(self):
        self.assertEqual(self.login().status_code, 302)

    @override_settings(SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO', 'https'))
    def test_admin_index_after_login(self):
        self.assertEqual(self.login().status_code, 302)
        self.client.raise_request_exception = True
        self.assertEqual(self.client.get('/admin/').status_code, 200)
