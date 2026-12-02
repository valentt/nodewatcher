#!/usr/bin/env python3
"""
Registration smoke test against a running nodewatcher (local or live), stdlib only.

What a person sees when creating an account, checked over HTTP:
  1. /account/register/ loads (200) and its CSS/JS load (200 each);
  2. the Country field offers suggestions (input list="..." + <datalist> with Croatia);
  3. POST of the form (with CSRF) ends on /account/register/complete/ and that page and its CSS/JS load;
  4. optional --mail-container (local): login refused before activation, the e-mailed link activates, login works.

Usage:
  python tests/smoke/registration_smoke.py --url http://localhost:8000 --mail-container nwtest-web-1
  python tests/smoke/registration_smoke.py --url https://nodes.otvorenamreza.eu --no-post
Exit code 0 = all checks passed, 1 = at least one failed. Each check prints one line PASS/FAIL.
"""
import argparse
import base64
import re
import subprocess
import html.parser
import http.cookiejar
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


class PageParser(html.parser.HTMLParser):
    """Collects form inputs, datalists and static asset links of one page."""

    def __init__(self):
        super().__init__()
        self.inputs = {}
        self.datalists = {}
        self.assets = []
        self._datalist = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ('input', 'select', 'textarea') and attrs.get('name'):
            self.inputs[attrs['name']] = attrs
        elif tag == 'datalist':
            self._datalist = attrs.get('id', '')
            self.datalists[self._datalist] = []
        elif tag == 'option' and self._datalist is not None:
            self.datalists[self._datalist].append(attrs.get('value', ''))
        elif tag == 'link' and attrs.get('rel') == 'stylesheet' and attrs.get('href'):
            self.assets.append(attrs['href'])
        elif tag == 'script' and attrs.get('src'):
            self.assets.append(attrs['src'])

    def handle_endtag(self, tag):
        if tag == 'datalist':
            self._datalist = None


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class Smoke(object):
    def __init__(self, url):
        self.url = url.rstrip('/')
        self.jar = http.cookiejar.CookieJar()
        cookies = urllib.request.HTTPCookieProcessor(self.jar)
        self.opener = urllib.request.build_opener(cookies)
        self.opener_noredirect = urllib.request.build_opener(cookies, NoRedirect)
        self.failed = 0

    def check(self, ok, name, detail=''):
        print('%s %s%s' % ('PASS' if ok else 'FAIL', name, (': ' + detail) if detail and not ok else ''))
        if not ok:
            self.failed += 1
        return ok

    def request(self, path, data=None, follow=True):
        url = path if path.startswith('http') else self.url + path
        body = urllib.parse.urlencode(data).encode() if data is not None else None
        req = urllib.request.Request(url, data=body, headers={'Referer': self.url + '/account/register/', 'User-Agent': 'nodewatcher-registration-smoke'})
        try:
            resp = (self.opener if follow else self.opener_noredirect).open(req, timeout=30)
            return resp.status, resp.headers, resp.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as error:
            return error.code, error.headers, error.read().decode('utf-8', 'replace')

    def parse(self, text):
        parser = PageParser()
        parser.feed(text)
        return parser

    def check_assets(self, page_name, parser):
        bad = []
        for asset in parser.assets:
            if asset.startswith('//') or (asset.startswith('http') and not asset.startswith(self.url)):
                continue  # external CDN, not ours
            status, _headers, _body = self.request(asset)
            if status != 200:
                bad.append('%s %s' % (status, asset))
        self.check(not bad, '%s: CSS/JS load (%d files)' % (page_name, len(parser.assets)), '; '.join(bad[:5]))

    def run(self, post, mail_container):
        status, _headers, text = self.request('/account/register/')
        if not self.check(status == 200, 'register page 200', str(status)):
            return
        page = self.parse(text)
        self.check_assets('register page', page)

        country = page.inputs.get('country', {})
        list_id = country.get('list', '')
        options = page.datalists.get(list_id, [])
        self.check(bool(list_id), 'country input has suggestion list', 'input has no list attribute')
        self.check('Croatia' in options, 'country suggestions contain Croatia', '%d options' % len(options))

        if not post:
            return
        stamp = time.strftime('%Y%m%d%H%M%S')
        password = 'Zelena-Lampa-%s!' % stamp[::-1]
        data = {name: attrs.get('value', '') for name, attrs in page.inputs.items() if attrs.get('type') not in ('checkbox', 'submit')}
        data.update({
            'username': 'smoketest%s' % stamp,
            'email': 'smoketest%s@example.org' % stamp,
            'password1': password,
            'password2': password,
            'first_name': 'Smoke',
            'last_name': 'Test',
            'phone_number': '091 000 0000',
            'country': 'Croatia',
        })
        data.pop('language', None)  # language switcher form on the same page
        data.pop('next', None)
        status, headers, text = self.request('/account/register/', data, follow=False)
        location = headers.get('Location', '') if headers else ''
        errors = [e.strip() for e in re.findall(r'class="(?:form-error|errorlist[^"]*)">\s*(?:<li>)?([^<]+)', text) if e.strip()]
        detail = '%s %s' % (status, location or ' | '.join(errors) or text[:200].replace('\n', ' '))
        if not self.check(status == 302 and location.endswith('/account/register/complete/'), 'register POST -> complete', detail):
            return
        print('INFO created inactive user %s' % data['username'])
        status, _headers, text = self.request('/account/register/complete/')
        self.check(status == 200, 'complete page 200', str(status))
        self.check_assets('complete page', self.parse(text))

        if not mail_container:
            print('INFO activation and login not checked (no --mail-container; live mail goes to the user)')
            return
        self.check(not self.login(data['username'], password), 'login refused before activation')
        link = self.activation_link(mail_container, data['username'])
        if not self.check(bool(link), 'activation e-mail with link', 'no link in docker logs of %s' % mail_container):
            return
        status, _headers, text = self.request(urllib.parse.urlparse(link).path)
        self.check(status == 200, 'activation link 200', str(status))
        self.check(self.login(data['username'], password), 'login after activation')

    def activation_link(self, container, username):
        """Console e-mail backend prints the mail to the container log; the signed key starts with base64("username")."""
        payload = base64.urlsafe_b64encode(('"%s"' % username).encode()).decode().rstrip('=')
        logs = subprocess.run(['docker', 'logs', '--since', '10m', container], capture_output=True, text=True, errors='replace')
        links = re.findall(r'https?://\S*/account/activate/%s:\S+/' % re.escape(payload), logs.stdout + logs.stderr)
        return links[-1] if links else ''

    def login(self, username, password):
        """True when the login form accepts the user (redirect), False when it shows the form again."""
        _status, _headers, text = self.request('/account/login/')
        token = self.parse(text).inputs.get('csrfmiddlewaretoken', {}).get('value', '')
        status, _headers, _text = self.request('/account/login/', {'csrfmiddlewaretoken': token, 'username': username, 'password': password}, follow=False)
        return status == 302


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--url', required=True, help='base URL, e.g. http://localhost:8000')
    parser.add_argument('--no-post', action='store_true', help='only check pages, do not create an account')
    parser.add_argument('--mail-container', help='local docker container with console e-mail backend (e.g. nwtest-web-1): also checks activation and login')
    args = parser.parse_args(argv)
    smoke = Smoke(args.url)
    smoke.run(not args.no_post, args.mail_container)
    print('RESULT %s (%d failed)' % ('OK' if not smoke.failed else 'FAILED', smoke.failed))
    return 1 if smoke.failed else 0


if __name__ == '__main__':
    sys.exit(main())
