from django.test import Client, TestCase


class FooterBrandingTest(TestCase):
    """
    Valent 02.12.2026: wlan slovenija is a dead project; pages say Otvorena mreža instead.
    """

    def test_footer_names_otvorena_mreza(self):
        page = Client().get('/account/register/complete/').content.decode()
        self.assertIn('Otvorena mreža', page)
        self.assertIn('https://otvorenamreza.eu/', page)
        self.assertNotIn('wlan slovenija', page)
        self.assertNotIn('wlan-si.net', page)
        self.assertNotIn('nodewatcher.net', page)

    def test_wlansi_footer_has_no_dead_links(self):
        from django.template import loader
        source = open(loader.get_template('footer.html').origin.name, encoding='utf-8').read()
        self.assertNotIn('wlan-si.net', source)
        for template_dir in ('nodewatcher/extra/wlansi/templates/footer.html',):
            self.assertNotIn('wlan-si.net', open(template_dir, encoding='utf-8').read())


class AccountsMenuButtonTest(TestCase):
    """Valent 02.12.2026: the account button top right had no text, only the arrow."""

    def test_anonymous_button_has_text(self):
        page = Client().get('/account/register/complete/').content.decode()
        button = page[page.index('dropdown-toggle'):]
        button = button[:button.index('</button>')]
        self.assertIn('Account', button)


class LandingLoginLinkTest(TestCase):
    """Valent 02.12.2026: the home page had only Register, no Login."""

    def test_anonymous_home_has_login(self):
        page = Client().get('/').content.decode()
        self.assertIn('href="/account/login/"', page)


class NoLanguageMenuTest(TestCase):
    """Valent 02.12.2026: only English for now, so no language menu."""

    def test_no_language_menu(self):
        for path in ('/', '/account/register/'):
            page = Client().get(path).content.decode()
            self.assertNotIn('id="langDropdown"', page, path)


class OneMapTest(TestCase):
    """Valent 02.12.2026: one map only, the modern one on the home page."""

    def test_old_map_redirects_home_and_no_detailed_map_link(self):
        response = Client().get('/map/')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/')
        self.assertNotIn('href="/map/"', Client().get('/').content.decode())
        self.assertNotIn('href="/map/"', Client().get('/account/register/complete/').content.decode())


class LandingInlineLoginTest(TestCase):
    """Valent 02.12.2026: log in right on the home page, without a separate page."""

    def test_home_has_login_form_that_logs_in(self):
        from django.contrib.auth import get_user_model
        get_user_model().objects.create_user('naslovnica', 'n@example.org', 'Naslovnica-Lozinka-77')
        client = Client(enforce_csrf_checks=True)
        page = client.get('/').content.decode()
        self.assertIn('id="loginPanel"', page)
        self.assertIn('action="/account/login/"', page)
        token = client.cookies['csrftoken'].value
        response = client.post('/account/login/', {'csrfmiddlewaretoken': token, 'username': 'naslovnica', 'password': 'Naslovnica-Lozinka-77', 'next': '/'})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/')


class ModernThemeTest(TestCase):
    # Valent 03.12.2026: old pages must look like the home page (dark glass, Inter, logo).

    def test_old_pages_load_modern_theme_and_logo(self):
        client = Client()
        for path in ('/list/', '/network/statistics/', '/account/password/reset/'):
            page = client.get(path).content.decode()
            self.assertIn('frontend/css/theme.css', page, path)
            self.assertIn('class="logo-icon"', page, path)
            # theme must come after every other stylesheet so it wins
            self.assertGreater(page.rfind('frontend/css/theme.css'), page.rfind('skyline/css/style.css'), path)

    def test_theme_is_light_and_not_purple(self):
        # Valent 03.12.2026: dark is unreadable, and purple is the AI cliche.
        import os
        css = open(os.path.join(os.path.dirname(__file__), 'static', 'frontend', 'css', 'theme.css'), encoding='utf-8').read().lower()
        self.assertIn('--bg-primary: #f6f7f9', css)
        self.assertIn('--text-primary: #111827', css)
        for purple in ('#6366f1', '#8b5cf6', '#a5b4fc', '#c7d2fe', '99, 102, 241', '139, 92, 246'):
            self.assertNotIn(purple, css)

    def test_theme_accent_is_sky_blue_not_green(self):
        # Valent 04.12.2026: green is not the Otvorena mreza colour, sky blue is.
        import os
        css = open(os.path.join(os.path.dirname(__file__), 'static', 'frontend', 'css', 'theme.css'), encoding='utf-8').read().lower()
        self.assertIn('--accent: #0ea5e9', css)
        for green in ('#0b6e4f', '#095c42', '11, 110, 79'):
            self.assertNotIn(green, css)

    def test_home_page_stays_dark(self):
        # Valent 04.12.2026: the dark home page was good, only the pages after login are light.
        page = Client().get('/').content.decode().lower()
        self.assertIn('dark_all', page)
        self.assertNotIn('--bg-primary: #f6f7f9', page)


class DemoModeTest(TestCase):
    """
    Valent 04.12.2026: while the network has no nodes the home page shows a simulated demo
    network, clearly marked DEMO (blinking in the header) so nobody thinks it is real;
    one click turns it off and shows the empty map. With real nodes there is no demo.
    """

    def test_empty_network_offers_demo_clearly_marked(self):
        page = Client().get('/').content.decode()
        self.assertIn('var NW_DEMO_AVAILABLE = true;', page)
        self.assertIn('id="demoBadge"', page)
        self.assertIn('id="demoBanner"', page)
        self.assertIn('id="demoToggle"', page)
        self.assertIn('nwDemoOff', page)

    def test_network_with_a_node_has_no_demo(self):
        from nodewatcher.core import models as core_models
        core_models.Node().save()
        page = Client().get('/').content.decode()
        self.assertIn('var NW_DEMO_AVAILABLE = false;', page)
