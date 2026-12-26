"""python3 tools/tests/test_open_https.py: offline. No tool may open anything except https on a known host."""
import os, sys, unittest, urllib.error, urllib.request

from hypothesis import given, strategies as st

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "sdk"))
import open_https  # noqa: E402
import tronergy  # noqa: E402
from open_https import ANY_HOST, KNOWN_HOSTS, AddressRefused, check  # noqa: E402

hosts = st.from_regex(r"[a-z0-9]{1,12}(\.[a-z0-9]{1,12}){1,3}", fullmatch=True)


class Check(unittest.TestCase):
    def test_known_hosts_pass(self):
        for host in KNOWN_HOSTS:
            self.assertEqual(check(f"https://{host}/x?y=1"), f"https://{host}/x?y=1")

    def test_tricks_are_refused(self):
        for url in ("", "file:///etc/passwd", "ftp://apiv2.tronergy.io/x", "http://apiv2.tronergy.io/", "//apiv2.tronergy.io/",
                    "https:///etc/passwd", "https://apiv2.tronergy.io.example.com/", "https://apiv2.tronergy.io@example.com/",
                    "https://name:" + "word@apiv2.tronergy.io/", "https://[bad/", "data:text/plain,x"):
            with self.subTest(url), self.assertRaises(AddressRefused):
                check(url)

    @given(st.text())
    def test_any_text_is_refused_or_leads_to_a_known_host(self, text):
        try:
            url = check(text)
        except AddressRefused:
            return
        self.assertIn(urllib.request.Request(url).host.split(":")[0].lower(), KNOWN_HOSTS)

    @given(hosts)
    def test_only_the_link_checker_may_leave_the_list(self, host):
        url = f"https://{host}/"
        self.assertEqual(check(url, ANY_HOST), url)
        if host not in KNOWN_HOSTS:
            self.assertRaises(AddressRefused, check, url)

    @given(st.sampled_from(["file", "ftp", "http", "data", "javascript", "gopher"]), hosts)
    def test_no_list_opens_another_scheme(self, scheme, host):
        self.assertRaises(AddressRefused, check, f"{scheme}://{host}/", ANY_HOST)


class Redirects(unittest.TestCase):
    def follow(self, handler, start, target):
        return handler.redirect_request(urllib.request.Request(start), None, 302, "Found", {}, target)

    def test_a_tool_does_not_follow_a_redirect_to_an_unknown_host(self):
        handler = open_https._CheckedRedirects(KNOWN_HOSTS)
        start = "https://apiv2.tronergy.io/a"
        self.assertEqual(self.follow(handler, start, "https://apiv2.tronergy.io/b").full_url, "https://apiv2.tronergy.io/b")
        self.assertRaises(AddressRefused, self.follow, handler, start, "https://example.com/")
        self.assertRaises(AddressRefused, self.follow, handler, start, "file:///etc/passwd")

    def test_the_api_key_does_not_follow_a_redirect_to_another_host(self):
        handler = tronergy._SameHostRedirects()
        start = "https://apiv2.tronergy.io/a"
        self.assertEqual(self.follow(handler, start, "https://apiv2.tronergy.io/b").full_url, "https://apiv2.tronergy.io/b")
        self.assertRaises(ValueError, self.follow, handler, start, "https://example.com/")


class Client(unittest.TestCase):
    def test_the_client_sends_nothing_without_https(self):
        for base in ("http://apiv2.tronergy.io", "file:///etc", "ftp://example.com", "apiv2.tronergy.io"):
            with self.subTest(base), self.assertRaises(ValueError):
                tronergy.Tronergy("omk_test", base_url=base).balance()


if __name__ == "__main__":
    unittest.main()
