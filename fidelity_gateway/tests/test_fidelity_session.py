"""Tests for FidelitySession -- authenticated JSON calls via the user's browser.

No browser, no network, no account. A fake page stands in for a
Playwright Page, which is enough because the module's whole job is
deciding WHAT to send, WHETHER it is allowed, and HOW to read the answer.

The properties that matter most, and why:

  * An order endpoint is refused unless the session was explicitly built
    to allow it. A generic "POST JSON to Fidelity" helper is otherwise
    one typo from submitting a real order.
  * An expired session RAISES. If it returned something falsy instead,
    "your session died" and "you have no open orders" would be the same
    value at the moment that difference matters most.
  * The CSRF token is sniffed, never configured -- a captured token
    expires at the next login.
"""

from __future__ import annotations

import json

import pytest

from engine.core.exceptions import ConfigurationError
from fidelity_gateway.session import (
    FIDELITY_ORIGIN,
    ORDER_ENDPOINTS,
    PLACE_ENDPOINTS,
    PREVIEW_ENDPOINTS,
    READ_ONLY_ENDPOINTS,
    FidelitySession,
    FidelitySessionError,
    FidelitySessionExpired,
    service_of,
)

PENDING = "/ftgw/digital/activityapi/api/v1/transactions/pending"
PLACE = "/ftgw/digital/trade-equity/placeOrder"
SIGNED_IN = f"{FIDELITY_ORIGIN}/ftgw/digital/traderplus"
SIGNIN = f"{FIDELITY_ORIGIN}/prgw/digital/signin/retail"


TRADE_URL = f"{FIDELITY_ORIGIN}/ftgw/digital/trade-equity/getquote"
ACTIVITY_URL = f"{FIDELITY_ORIGIN}/ftgw/digital/activityapi/api/v1/transactions/pending"


class FakeRequest:
    """A request the page made. It has a URL because headers are keyed
    by the BACKEND it was aimed at -- Fidelity brands appid/appname per
    service, and replaying one service's across all of them is what drew
    a 403 on a live order readback."""

    def __init__(self, headers, url=TRADE_URL):
        self.headers = headers
        self.url = url


class FakePage:
    def __init__(self, url=SIGNED_IN, result=None, raises=None):
        self.url = url
        self.handlers = {}
        self.evaluated = []
        self.goto_urls = []
        self.waits = []
        self._result = result or {"status": 200, "url": SIGNED_IN, "body": "{}"}
        self._raises = raises

    def on(self, event, handler):
        self.handlers.setdefault(event, []).append(handler)

    def emit_request(self, headers, url=TRADE_URL):
        for handler in self.handlers.get("request", []):
            handler(FakeRequest(headers, url))

    def evaluate(self, script, arg):
        self.evaluated.append(arg)
        if self._raises:
            raise self._raises
        return self._result

    def goto(self, url):
        self.goto_urls.append(url)

    def wait_for_load_state(self, *a, **k):
        pass

    def wait_for_timeout(self, ms):
        self.waits.append(ms)


class QueueingPage(FakePage):
    """Delivers requests the way Playwright's sync API does: only while a
    Playwright call is in flight. FakePage hands each request straight to
    the handlers, which no real page does -- so it could not tell a wait
    that lets events through from one that starves them."""

    def __init__(self, **kw):
        super().__init__(**kw)
        self.queued = []

    def emit_request(self, headers, url=TRADE_URL):
        self.queued.append(FakeRequest(headers, url))

    def wait_for_timeout(self, ms):
        super().wait_for_timeout(ms)
        while self.queued:
            request = self.queued.pop(0)
            for handler in self.handlers.get("request", []):
                handler(request)


ACTIVITY_HEADERS = {
    "x-csrf-token": "TOKEN-ACTIVITY",
    "appid": "AP182052",
    "appname": "Trader Plus Web",
}

AUTH_HEADERS = {
    "x-csrf-token": "TOKEN-ABC",
    "appid": "AP145890",
    "appname": "Trader Dashboard",
    "cookie": "should-not-be-replayed",
}


def _ready(**kw):
    page = FakePage(**kw)
    session = FidelitySession(page, **kw.pop("session_kw", {}))
    session.attach()
    # Both backends, because these tests POST to both and each now
    # carries its own header set.
    page.emit_request(AUTH_HEADERS, TRADE_URL)
    page.emit_request(AUTH_HEADERS, ACTIVITY_URL)
    return session, page


def _ready_with(result=None, allow_orders=False, url=SIGNED_IN, raises=None, allow_preview=False):
    page = FakePage(url=url, result=result, raises=raises)
    session = FidelitySession(
        page,
        allow_order_endpoints=allow_orders,
        allow_preview_endpoints=allow_preview,
    )
    session.attach()
    page.emit_request(AUTH_HEADERS, TRADE_URL)
    page.emit_request(AUTH_HEADERS, ACTIVITY_URL)
    return session, page


# -- credential sniffing -----------------------------------------------


def test_the_csrf_token_is_lifted_from_the_pages_own_request():
    session, _page = _ready_with()
    assert session.has_credentials is True
    assert session.csrf_token == "TOKEN-ABC"


def test_requests_without_a_csrf_token_are_ignored():
    """Most requests a page makes are not authenticated calls."""
    page = FakePage()
    session = FidelitySession(page)
    session.attach()
    page.emit_request({"accept": "application/json"})
    assert session.has_credentials is False


def test_header_names_are_matched_case_insensitively():
    page = FakePage()
    session = FidelitySession(page)
    session.attach()
    page.emit_request({"X-CSRF-Token": "MIXED", "AppId": "AP1"})
    assert session.csrf_token == "MIXED"


def test_a_sniffing_failure_never_escapes_into_the_page():
    """This runs inside a Playwright event handler -- an exception would
    surface in the middle of an unrelated page interaction."""

    class Hostile:
        @property
        def headers(self):
            raise RuntimeError("boom")

    page = FakePage()
    session = FidelitySession(page)
    session.attach()
    for handler in page.handlers["request"]:
        handler(Hostile())  # must not raise
    assert session.has_credentials is False


def test_only_the_three_auth_headers_are_replayed():
    """Cookies and sec-* headers are the browser's business. Replaying
    them from script is unnecessary and would make our request look
    unlike the page's own."""
    session, page = _ready_with()
    session.post_json(PENDING, {})
    sent_headers = page.evaluated[0][2]
    assert sent_headers["x-csrf-token"] == "TOKEN-ABC"
    assert "cookie" not in sent_headers


def test_wait_for_credentials_requires_attach_first():
    session = FidelitySession(FakePage())
    with pytest.raises(ConfigurationError, match="attach"):
        session.wait_for_credentials(timeout_seconds=0.1)


def test_wait_for_credentials_times_out_with_an_actionable_message():
    page = FakePage()
    session = FidelitySession(page)
    session.attach()
    with pytest.raises(FidelitySessionError, match="prime"):
        session.wait_for_credentials(timeout_seconds=0.2)


def test_waiting_for_credentials_lets_the_page_deliver_its_requests():
    """Playwright's sync API dispatches page events only inside a
    Playwright call. A wait built on time.sleep never lets the request it
    is waiting for reach _on_request, and times out beside a perfectly
    good session."""
    page = QueueingPage()
    session = FidelitySession(page)
    session.attach()
    page.emit_request(AUTH_HEADERS, TRADE_URL)  # made by the page, not yet delivered
    assert session.has_credentials is False

    session.wait_for_credentials(timeout_seconds=2.0)
    assert session.has_credentials is True
    assert page.waits, "never yielded to Playwright"


def test_a_page_closed_while_waiting_reads_as_gone_not_as_a_timeout():
    class ClosedPage(FakePage):
        def wait_for_timeout(self, ms):
            raise RuntimeError("Target page, context or browser has been closed")

    session = FidelitySession(ClosedPage())
    session.attach()
    with pytest.raises(FidelitySessionExpired, match="page is gone"):
        session.wait_for_credentials(timeout_seconds=2.0)


def test_prime_navigates_to_traderplus_to_provoke_a_request():
    page = FakePage()
    FidelitySession(page).prime()
    assert page.goto_urls == [f"{FIDELITY_ORIGIN}/ftgw/digital/traderplus"]


def test_prime_never_moves_a_tab_off_the_sign_in_page():
    page = FakePage(url=SIGNIN)
    with pytest.raises(FidelitySessionExpired, match="sign-in page"):
        FidelitySession(page).prime()
    assert page.goto_urls == []


def test_forgetting_the_token_keeps_what_names_the_backend():
    page = FakePage()
    session = FidelitySession(page)
    session.attach()
    headers = {"x-csrf-token": "old", "appid": "AP1"}
    page.emit_request(headers, url=ACTIVITY_URL)
    session.forget_token()
    assert not session.has_credentials
    assert session.headers_for(PENDING) == {"appid": "AP1"}


def test_waiting_for_a_backends_headers_ends_when_the_page_shows_them():
    class Loading(FakePage):
        def wait_for_timeout(self, ms):
            self.emit_request({"appid": "AP1"}, url=ACTIVITY_URL)

    session = FidelitySession(Loading())
    session.attach()
    assert session.wait_for_headers(PENDING, 5.0) is True
    assert FidelitySession(FakePage()).wait_for_headers(PENDING, 0.0) is False


def test_a_refusal_says_when_the_backends_headers_were_never_seen():
    page = FakePage(result={"status": 400, "body": "malformed", "url": ""})
    session = FidelitySession(page)
    session.attach()
    page.emit_request({"x-csrf-token": "t"})  # another backend's
    with pytest.raises(FidelitySessionError, match=r"without 'activityapi' headers.*malformed"):
        session.post_json(PENDING, {})
    page.emit_request({"appid": "AP1"}, url=ACTIVITY_URL)
    with pytest.raises(FidelitySessionError, match="returned 400: malformed"):
        session.post_json(PENDING, {})


# -- the order-endpoint gate -------------------------------------------


@pytest.mark.parametrize("path", sorted(ORDER_ENDPOINTS))
def test_order_endpoints_are_refused_on_a_read_only_session(path):
    """Every state-changing endpoint, preview and place alike.

    Matches on the refusal, not on the wording: preview and place now
    give different messages because they are different capabilities, and
    pinning the prose would make this test about the sentence rather
    than about the gate.
    """
    session, _ = _ready_with()
    with pytest.raises(ConfigurationError):
        session.post_json(path, {})


@pytest.mark.parametrize("path", sorted(PLACE_ENDPOINTS))
def test_preview_permission_never_unlocks_placing(path):
    """THE POINT OF THE SPLIT.

    A dry-run adapter holds allow_preview_endpoints and must not be one
    typo away from submitting. Preview mints the confNum and commits
    nothing; place takes that confNum and commits. Granting the first
    must never grant the second.
    """
    session, _ = _ready_with(allow_preview=True)
    with pytest.raises(ConfigurationError, match="PLACES OR CANCELS A REAL ORDER"):
        session.post_json(path, {})


@pytest.mark.parametrize("path", sorted(PREVIEW_ENDPOINTS))
def test_preview_permission_allows_previewing(path):
    session, page = _ready_with(allow_preview=True)
    session.post_json(path, {})
    assert page.evaluated[0][0] == path


@pytest.mark.parametrize("path", sorted(PREVIEW_ENDPOINTS))
def test_place_permission_implies_preview_permission(path):
    """Placing needs a confNum only preview can mint, so the stronger
    capability has to carry the weaker one or nothing could ever place."""
    session, page = _ready_with(allow_orders=True)
    session.post_json(path, {})
    assert page.evaluated[0][0] == path


@pytest.mark.parametrize("path", sorted(ORDER_ENDPOINTS))
def test_order_endpoints_are_permitted_once_explicitly_enabled(path):
    session, page = _ready_with(allow_orders=True)
    session.post_json(path, {})
    assert page.evaluated[0][0] == path


def test_read_only_endpoints_need_no_opt_in():
    session, page = _ready_with()
    session.post_json(PENDING, {})
    assert page.evaluated[0][0] == PENDING


def test_cancel_is_gated_too_even_though_it_only_reduces_exposure():
    """A gate you can reason about beats one with exceptions in it."""
    assert "/ftgw/digital/trade-equity/cancelPlaceOrder" in ORDER_ENDPOINTS


def test_an_unknown_endpoint_is_refused_rather_than_forwarded():
    """An allowlist that silently accepts anything is not an allowlist."""
    session, _ = _ready_with(allow_orders=True)
    with pytest.raises(ConfigurationError, match="not a known Fidelity endpoint"):
        session.post_json("/ftgw/digital/trade-equity/somethingNew", {})


def test_a_full_url_is_refused():
    """Site-relative only -- this can talk to exactly one origin, and that
    must not depend on the caller getting it right."""
    session, _ = _ready_with()
    with pytest.raises(ConfigurationError, match="site-relative"):
        session.post_json("https://evil.example.com/steal", {})


def test_read_only_and_order_endpoint_sets_do_not_overlap():
    assert READ_ONLY_ENDPOINTS.isdisjoint(ORDER_ENDPOINTS)


# -- session expiry ----------------------------------------------------


def test_a_redirect_into_signin_raises_expired_not_empty_data():
    """THE failure mode worth naming: an expired session usually returns
    200 with a login page, not a 401. Parsed naively that is an empty
    order list, which would read as 'no open orders' at exactly the wrong
    moment."""
    session, _ = _ready_with(result={"status": 200, "url": SIGNIN, "body": "<html>sign in</html>"})
    with pytest.raises(FidelitySessionExpired, match="expired"):
        session.post_json(PENDING, {})


@pytest.mark.parametrize("status", [401, 403])
def test_auth_statuses_raise_expired(status):
    session, _ = _ready_with(result={"status": status, "url": SIGNED_IN, "body": ""})
    with pytest.raises(FidelitySessionExpired):
        session.post_json(PENDING, {})


def test_a_page_sitting_on_signin_is_refused_before_any_request():
    session, page = _ready_with(url=SIGNIN)
    with pytest.raises(FidelitySessionExpired, match="sign-in"):
        session.post_json(PENDING, {})
    assert page.evaluated == [], "a request was issued despite an expired session"


def test_expired_is_distinguishable_from_a_transport_error():
    """The two need different responses -- halt-and-alert versus retry --
    so they must not share a type."""
    assert issubclass(FidelitySessionExpired, FidelitySessionError)
    assert not issubclass(FidelitySessionError, FidelitySessionExpired)


# -- responses ---------------------------------------------------------


def test_a_json_body_is_parsed():
    payload = {"data": {"orders": [{"orderNum": "2C3239SF"}]}}
    session, _ = _ready_with(result={"status": 200, "url": SIGNED_IN, "body": json.dumps(payload)})
    assert session.post_json(PENDING, {}) == payload


def test_html_where_json_was_expected_says_so():
    session, _ = _ready_with(result={"status": 200, "url": SIGNED_IN, "body": "<html>nope</html>"})
    with pytest.raises(FidelitySessionError, match="looks like HTML"):
        session.post_json(PENDING, {})


def test_a_server_error_reports_its_status():
    session, _ = _ready_with(result={"status": 500, "url": SIGNED_IN, "body": "oops"})
    with pytest.raises(FidelitySessionError, match="500"):
        session.post_json(PENDING, {})


def test_an_evaluate_failure_is_wrapped_not_leaked():
    session, _ = _ready_with(raises=RuntimeError("page crashed"))
    with pytest.raises(FidelitySessionError, match="failed in the page"):
        session.post_json(PENDING, {})


def test_posting_without_credentials_says_what_to_do():
    page = FakePage()
    session = FidelitySession(page)
    session.attach()
    with pytest.raises(FidelitySessionError, match="wait_for_credentials"):
        session.post_json(PENDING, {})


def test_the_payload_is_sent_as_given():
    session, page = _ready_with()
    session.post_json(PENDING, {"acctNum": "999888777"})
    assert page.evaluated[0][1] == {"acctNum": "999888777"}


# --- headers are PER BACKEND ------------------------------------------
#
# Learned from a live run, not from reading. An order was placed
# perfectly through trade-equity and the readback from activityapi
# returned 403 -- because one flat header dict meant trade-equity's
# appid (AP145890 "Trader Dashboard") was replayed to a backend that
# uses AP182052 "Trader Plus Web". The error then blamed the login,
# which was fine the whole time.


def test_each_backend_gets_its_own_headers():
    page = FakePage()
    session = FidelitySession(page)
    session.attach()
    page.emit_request(AUTH_HEADERS, TRADE_URL)
    page.emit_request(ACTIVITY_HEADERS, ACTIVITY_URL)

    assert session.headers_for(PLACE)["appid"] == "AP145890"
    assert session.headers_for(PENDING)["appid"] == "AP182052"


def test_one_backends_appid_is_never_sent_to_another():
    """THE REGRESSION. Only trade-equity has been seen; a call to
    activityapi must NOT borrow its appid."""
    page = FakePage()
    session = FidelitySession(page)
    session.attach()
    page.emit_request(AUTH_HEADERS, TRADE_URL)

    assert session.headers_for(PENDING) == {}
    session.post_json(PENDING, {})
    sent = page.evaluated[0][2]
    assert sent.get("appid") is None, "another backend's appid leaked across"


def test_a_backend_never_seen_is_reported_as_such_not_as_a_dead_login():
    """A 403 with no observed headers is a HEADER problem. Calling it an
    expired session sends an operator to re-authenticate something that
    is working, which is exactly what happened."""
    page = FakePage(result={"status": 403, "url": SIGNED_IN, "body": ""})
    session = FidelitySession(page)
    session.attach()
    page.emit_request(AUTH_HEADERS, TRADE_URL)

    with pytest.raises(FidelitySessionError) as caught:
        session.post_json(PENDING, {})
    message = str(caught.value)
    assert "NOT an expired login" in message
    assert "activityapi" in message
    assert "trade-equity" in message, "should name what HAS been observed"
    assert not isinstance(caught.value, FidelitySessionExpired)


def test_a_403_with_that_backends_own_headers_still_means_expired():
    """The other half: once we ARE sending what the backend expects, a
    403 is what it has always been."""
    page = FakePage(result={"status": 403, "url": SIGNED_IN, "body": ""})
    session = FidelitySession(page)
    session.attach()
    page.emit_request(ACTIVITY_HEADERS, ACTIVITY_URL)
    with pytest.raises(FidelitySessionExpired):
        session.post_json(PENDING, {})


def test_headers_are_sniffed_without_requiring_a_csrf_token():
    """activityapi sends no x-csrf-token at all. The first sniffer
    required one to record anything, so that backend's headers were
    permanently unobservable and no amount of browsing would have fixed
    the replay."""
    page = FakePage()
    session = FidelitySession(page)
    session.attach()
    page.emit_request({"appid": "AP182052", "appname": "Trader Plus Web"}, ACTIVITY_URL)
    assert session.headers_for(PENDING)["appid"] == "AP182052"


def test_third_party_requests_are_not_sniffed():
    """The site loads a device-fingerprinting iframe. Its headers are not
    ours to replay and must not end up on a brokerage call."""
    page = FakePage()
    session = FidelitySession(page)
    session.attach()
    page.emit_request({"appid": "VENDOR"}, "https://h.online-metrix.net/f244Ev1FL3i")
    assert session.observed_services == ()


@pytest.mark.parametrize(
    "path,expected",
    [
        ("/ftgw/digital/trade-equity/placeOrder", "trade-equity"),
        ("/ftgw/digital/activityapi/api/v1/transactions/pending", "activityapi"),
        ("/ftgw/digital/traderplus-api/api/positions/v1", "traderplus-api"),
        ("https://digital.fidelity.com/ftgw/digital/trade-equity/getquote?x=1", "trade-equity"),
        ("/prgw/digital/signin/retail", "prgw"),
    ],
)
def test_the_backend_is_read_off_the_path(path, expected):
    assert service_of(path) == expected


# --- what the live loop needs ------------------------------------------------


def test_session_failures_are_waited_out_by_the_live_loop():
    """An expired session or a dropped transport clears without anyone
    touching the engine, so the loop skips the tick rather than stopping.
    Still a RuntimeError, for callers that already catch one."""
    from engine.core.exceptions import BrokerUnavailableError

    assert issubclass(FidelitySessionError, BrokerUnavailableError)
    assert issubclass(FidelitySessionExpired, BrokerUnavailableError)
    assert issubclass(FidelitySessionError, RuntimeError)
    assert not issubclass(FidelitySessionError, ConfigurationError)


def test_a_session_says_what_it_may_do():
    read_only = FidelitySession(FakePage())
    assert (read_only.allows_previews, read_only.allows_orders) == (False, False)
    previews = FidelitySession(FakePage(), allow_preview_endpoints=True)
    assert (previews.allows_previews, previews.allows_orders) == (True, False)
    orders = FidelitySession(FakePage(), allow_order_endpoints=True)
    assert (orders.allows_previews, orders.allows_orders) == (True, True)
