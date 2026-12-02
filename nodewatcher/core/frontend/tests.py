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
