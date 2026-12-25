"""Two extra offline assertions for the HTTPX replay. Run with pytest explicitly."""

import httpcore
import httpx
import pytest


@pytest.mark.parametrize("host", ["example.com", "other.example"])
def test_scoped_exception(host):
    proxy = "http://127.0.0.1:8031"
    bypass = "http://example.com"
    if httpx.__version__ == "0.27.2":
        with pytest.warns(DeprecationWarning):
            client = httpx.Client(proxies={"all://": proxy, bypass: None}, trust_env=False)
    else:
        assert httpx.__version__ == "0.28.0"
        mounts = {"all://": httpx.HTTPTransport(proxy=proxy, trust_env=False), bypass: None}
        client = httpx.Client(mounts=mounts, trust_env=False)

    with client:
        route = client._transport_for_url(httpx.URL("http://" + host))
        if host == "example.com":
            assert route is client._transport
        else:
            assert isinstance(route._pool, httpcore.HTTPProxy)
            assert route._pool._proxy_url == httpcore.URL(proxy)
