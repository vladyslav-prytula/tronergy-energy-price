"""The only way the tools in this folder open a web address.

urllib also opens file:// and ftp:// addresses, and follows a redirect to any place. This helper takes https only,
and only the hosts named here, also after a redirect.
"""
import os
import ssl
import urllib.request
from urllib.parse import urlsplit

KNOWN_HOSTS = frozenset({
    "apiv2.tronergy.io",             # live price and price history
    "vladyslav-prytula.github.io",   # this website
    "api.indexnow.org",              # tells search engines about changed pages
    "tron-rpc.publicnode.com",       # public TRON node for the fee study
})
ANY_HOST = None  # only for the link checker, which must follow every link on the pages


class AddressRefused(ValueError):
    """The address is not https, or its host is not on the list."""


def check(url, hosts=KNOWN_HOSTS):
    """Return the address, or raise AddressRefused."""
    try:
        parts = urlsplit(url)
        host = parts.hostname
    except ValueError as error:
        raise AddressRefused(f"not an address: {url!r}") from error
    if parts.scheme != "https" or not host:
        raise AddressRefused(f"only https addresses are opened: {url!r}")
    if parts.username is not None or parts.password is not None:
        raise AddressRefused(f"an address with a name or password in it: {host}")
    if hosts is not ANY_HOST and host not in hosts:
        raise AddressRefused(f"host is not on the list in tools/open_https.py: {host}")
    return url


def _tls():
    # python.org builds for macOS come without root certificates, so take the ones of the system.
    cafile = os.environ.get("SSL_CERT_FILE")
    if not cafile and os.path.exists("/etc/ssl/cert.pem"):
        cafile = "/etc/ssl/cert.pem"
    return ssl.create_default_context(cafile=cafile)


class _CheckedRedirects(urllib.request.HTTPRedirectHandler):
    def __init__(self, hosts):
        self.hosts = hosts

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check(newurl, self.hosts)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def open_https(url, *, data=None, headers=None, method=None, timeout=30, hosts=KNOWN_HOSTS):
    """Open one address. Raises the same errors as urllib.request.urlopen, and AddressRefused."""
    request = urllib.request.Request(check(url, hosts), data=data, headers=headers or {}, method=method)
    opener = urllib.request.OpenerDirector()  # empty: it knows neither file:// nor ftp:// nor http://
    for handler in (urllib.request.ProxyHandler(), urllib.request.HTTPSHandler(context=_tls()), _CheckedRedirects(hosts),
                    urllib.request.HTTPDefaultErrorHandler(), urllib.request.HTTPErrorProcessor()):
        opener.add_handler(handler)
    return opener.open(request, timeout=timeout)
