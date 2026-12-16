# fidelity_gateway/

Everything that talks to Fidelity: a Playwright-driven browser session,
the JSON API that session exposes, and the tooling used to discover and
verify both. Self-contained on purpose — open a session **in this
directory** and you have the whole integration in front of you without
the backtesting engine, the sweep machinery, or the web stack.

```bash
pip install -r ../requirements-fidelity.txt   # playwright, websockets; fidelity-api + pyotp only for recon's legacy modes
```

Nothing on a working path logs in. Two ways reach the Fidelity tab you
signed into by hand:

- **The browser-extension bridge** (preferred): the Fidelity Bridge
  extension connects to `bridge/`'s server. No launch flags, no second
  profile. See "The browser-extension bridge" below.
- **A remote-debugging port**: attach over CDP to a Chromium browser you
  started with `--remote-debugging-port=9222` and its own
  `--user-data-dir`.

Only `recon.py`'s legacy launched-browser modes log in, and Fidelity
refuses those. Run the scripts as modules from the repo root:

```bash
python -m fidelity_gateway.bridge check --account <number> --account-name "<name>"
python -m fidelity_gateway.bridge host --config config/fidelity_live.yaml --socket S --control-dir D
python -m fidelity_gateway.bridge build-extension   # after a pull: then Reload now in the popup
python -m fidelity_gateway.bridge keygen --notify   # the notification app's own key
python -m fidelity_gateway.bridge serve --notify    # a bare bridge with the apps' listener, to try it out
python -m fidelity_gateway.bridge keygen --notifier # the trader notifier's key, VAI_NOTIFIER_KEY
python -m fidelity_gateway.bridge notifier          # the same app's notifications for Alpaca deployments
python -m fidelity_gateway.place_test_order --account <number> --check-only [--bridge]
python -m fidelity_gateway.recon --cdp-url http://localhost:9222 --account <number> \
    --i-understand-this-logs-into-my-real-brokerage-account
```

| File | Does |
|---|---|
| `session.py` | Issues every JSON call with `fetch()` inside the page you are signed into, replaying the auth headers it sniffs per backend. Owns the read-only / preview / place endpoint allowlists that gate every request. Never logs in. |
| `broker.py` | **Preview-only** adapter: quotes, previews (which mint a confNum and commit nothing), orders, positions, settled cash. The same `LiveBroker` shape as `engine/brokers/alpaca_broker.py`; its `submit_*` methods stop at the preview. |
| `placing_broker.py` | The **write** path: places and cancels real orders behind five explicit gates, journals each confNum before committing, and reads the journal back at construction. A separate class so a preview caller cannot reach it by accident. |
| `capture.py` | Records the browser's own JSON traffic to a HAR-like capture. |
| `analyze_har.py` | Reads a DevTools HAR export; `--redact` scrubs one before it leaves the machine. |
| `options_capture.py` | Reads Trader+'s option replies for a fund out of a DevTools HAR (`key-statistics`, `option-expirations`, `slo-chain`): implied and historical volatility percentiles, put/call ratios, at-the-money IV, 25-delta skew, near-chain dealer gamma. `--out` appends each as a `timestamp,close` series stamped at the capture. One capture is one moment. |
| `options_live.py` | The same readings read live: three GETs of market data (`session.READ_ONLY_GET_ENDPOINTS`, the extension's `get` command from 0.8.0) through a `FidelitySession`. The bridge host runs it once a trading day after the close, with nothing attached, for `live.fidelity.bridge.options.symbols` (off while empty), and appends to `data/external/`. Never navigates, previews or places. |
| `recon.py` | Reconnaissance, not reconciliation: with `--cdp-url`, records your browser's traffic while you use it. Its launched-browser modes are kept for the record; Fidelity refuses them. |
| `quotes.py` | `FidelityQuotes`: Fidelity's real-time quote (`getquote`, read-only) as the engine's second data source (`engine/core/quotes.QuoteSource`, `live.secondary_feed`). Its time fields (the bid and ask's, and the last trade's, separately: before the open Fidelity's last is yesterday's close) are not captured yet, so no quote is used until they are. |
| `place_test_order.py` | Places one small order through the gated adapter — the manual end-to-end check. `--check-only` is the recovery report; `--bridge` goes through the extension instead of a debugging port. |
| `bridge/` | The browser-extension route. `BridgeServer` (WebSocket, client allow/block lists, HMAC handshake), `BridgePage` (stands in for a Playwright page, so `FidelitySession` is unchanged), `OrderReports` (the extension's order confirmations), the API key in `.env`, and `python -m fidelity_gateway.bridge keygen \| serve \| host \| check`. `host.py` is the deployment's bridge host (below), `attach.py` a trader's end of it, `local.py` the line between them, `readiness.py` the ready-or-why checklist, `signin.py` when the sign-in began, when Fidelity ends it and what to say. The notifications apps hear: `Notifications` (`notifications.py`), served by `NotificationServer` (`notify_server.py`, `notify_protocol.py`), which the host runs. `book.py` reads the trading book apps are shown (open lots, last sales, today's profit, each journal day's totals as `days`, and the ledger's cash, settling, available and value as `funds`) from the trader's ledger and fill journal, read-only. `trader_notifier.py` tells the same app about Alpaca deployments, which no bridge sees, from their traders' journals (below), and `forecast_feed.py` relays each fund's forecast and the day's calendar to it from the web server, `algorithm_feed.py` what each deployment trades now. |
| `tests/` | This section's own suite. `test_broker_selection.py`/`test_broker_contract.py` (the engine↔fidelity_gateway seam) live in the ROOT `tests/` instead — see `tests/CLAUDE.md`. |

## The browser-extension bridge

The extension is its own repository (`AshitakaLax/fidelity-bridge-chrome-extension`),
checked out here as the submodule `fidelity-bridge-chrome-extension/`
(`git submodule update --init`). It is separate on purpose: what the
extension allows cannot be changed from this repository. Its README
covers installing it; `PROTOCOL.md` there is the wire protocol both sides
implement.

- **Two independent locks on orders.** `FidelitySession`'s endpoint
  allowlist here, and the extension's own
  (`fidelity-bridge-chrome-extension/src/lib/endpoints.js`). The
  extension's previews and orders are each a switch in its settings, off
  by default. `test_bridge_extension.py` fails if the two allowlists stop
  naming the same paths.
- **The API key** is `FIDELITY_BRIDGE_API_KEY`, read from the environment
  or `.env`, and never accepted on a command line. `keygen` appends it to
  `.env` and refuses to replace an existing one. You paste the same key
  into the extension's welcome form.
- **Addresses.** The server refuses clients outside `--allow-client`
  (default: this computer) or on `--block-client`. The extension refuses
  engines outside its own allowed and blocked lists.
- **Nothing is ever sent as a script.** `BridgePage.evaluate` accepts
  only `session.FETCH_SCRIPT` and `session.GET_SCRIPT` and turns them into
  the extension's fixed `fetch` and `get` commands.
- **A GET reads market data only.** `session.get_json` and the extension's
  `get` share one list of three option pages and the query names each
  takes (`READ_ONLY_GET_ENDPOINTS`; a test holds the two equal). The engine
  sets no header and no body, and allowing trading widens nothing.
- **Refused versus possibly sent.** A refusal made before anything was
  sent is a `BridgeRefusal`, which is a `ConfigurationError`. Anything
  that might have reached Fidelity is a `BridgeError`. `FidelitySession`
  passes `ConfigurationError` through unwrapped, so the placing broker
  calls only the second kind ambiguous.
- **Order reports: the extension's confirmations.** The extension reads
  each order it sent off the replies it relays (its own transcription of
  `derive_order_state`) and pushes every change back as an `order` event:
  accepted, working, partly filled, filled, cancelled, rejected, refused,
  or unknown. On connecting it resends its whole log (`orders`), so a
  reply the engine stopped waiting for still arrives.
  `bridge/order_reports.py` checks, keeps, logs and optionally files
  them. Each report is sent before the response that caused it, so a
  request returns with its report already in.
- **The engine's status goes the other way.** `BridgeServer.set_engine_status`
  sends what the engine is doing (mode, state and why, algorithm, last
  tick) on every connect and change; `FidelityLiveConnection.report`
  merges fields into it. The extension shows it in its popup and badge,
  logs it, and toasts a halt. `cli.py live` reports each tick through
  `LiveTradingLoop`'s `tick_listener`.
- **And the extension's state goes to the Live page.**
  `BridgeServer.connection_report` (connected and since when, last heard
  from, the client address, its version against the expected ones, its
  switches -- "place" is "Allow trading" -- and the bridge URL; never the
  key) reaches the trader's status file through `cli.py`'s
  `_fidelity_status`, with the account's display name. The account itself
  is a one-way tag, `engine/trading/operator_control.account_tag`, in the
  loop's status and the supervisor's alike. The page shows it in its own
  Fidelity section.
- **Versions.** Every connecting extension is sent the versions this
  engine expects (`bridge/versions.py`): `MINIMUM_EXTENSION_VERSION`,
  and the one checked out in the submodule. The server logs when the
  one connecting is older, and its popup says what to do.
  `python -m fidelity_gateway.bridge build-extension` builds the
  submodule into the folder the browser loads; the popup then offers
  **Reload now**.
- **Calls from the extension** reach handlers the engine registers with
  `register_call` (each on its own thread). `ConfigurationError` comes
  back as `invalid`, `PermissionError` as `not_allowed`, an unregistered
  method as `unknown_method`. The only ones today are the algorithm
  editor's (`research/strategies/live_algorithm.py`).
- **A report is a witness, never an instruction.**
  `FidelityBroker.get_order_by_client_id` compares its own reading
  against the report. Agreement on a fill logs "ORDER COMPLETE ...
  confirmed by the browser extension", and a disagreement logs an error
  with both readings. Fills still come only from the engine's own
  reading, and nothing places, cancels or books because of a report.
- **A reload never drops a request.** When the extension is about to
  reload (an update) or reconnect (new settings) it refuses what arrives
  with code `reloading` -- before anything is sent, so the engine waits it
  out (`UNAVAILABLE_CODES`) -- and a reload is not even accepted while a
  request is running. A test pins that the code the extension sends is one
  the engine waits out.
- **Tests.** The protocol and address-policy tests reproduce the
  extension's shared vectors (`tests/vectors/`). The extension's own
  `npm run smoke` drives its pages in a real browser against a stand-in
  for this engine (run it from the submodule after a change to either).
  `test_bridge_extension.py` runs the extension's real background
  (`background-core.js`, with its own browser fakes and a small fake
  Fidelity that fills orders) under Node against a live `BridgeServer`,
  and against a `BridgeHost` with a trader attached the way a session
  attaches. It skips when Node or the submodule is missing.

## The bridge host: up between sessions

A deployment's bridge used to start inside each session's `cli.py live`
and stop with it: nothing listened between sessions, every failed start
closed and reopened the extension's connection, and anything else that
wanted the port (a check, a run by hand) fought the trader for it --
10-23, 65 failed starts on "Address already in use", the cause only in a
container log. `bridge/host.py`'s `BridgeHost` (the compose
`fidelity-bridge` service) now holds the port for the deployment's life:

- **Traders attach, they do not listen.** With `VAI_BRIDGE_SOCKET` set,
  `open_bridge()` returns an `AttachedBridge` (`attach.py`) over the host's
  Unix socket instead of a `BridgeServer` -- the same surface, so
  `connect_live`, `bridge check` and `place_test_order --bridge` are
  unchanged. On attaching it is handed everything the extension already
  said (auth headers per backend, the tab, the switches, the order log),
  so a session is connected in seconds. A host that is not running is
  `BridgeUnavailable`; it never falls back to listening itself.
- **The errors keep their meaning across the link** (`local.py`):
  unavailable and refused mean nothing was sent; anything else -- the link
  failing with a request in flight included -- may have reached Fidelity,
  so the placing broker's ambiguity rule is unchanged.
- **One process attached at a time.** A second is refused, naming the
  first.
- **One extension at a time, and the one connected keeps it**
  (`server.py`'s docstring). Another from the same address replaces it (a
  browser restart); one from another address is turned away -- closed with
  1008, which the extension retries with its backoff, never a `denied`,
  which it reads as a wrong key -- unless the connected one has gone silent
  for 60 s, or has been connected 30 s with no signed-in Fidelity tab. Two
  browsers used to replace each other every second (10-26). The refusal is
  `last_refused`, and readiness shows it as a warning on the extension.
- **Readiness** (`readiness.py`, pure): listening; the extension connected
  and heard from in 60 s; its version (a warning only); the Fidelity tab
  signed in (`session.tab_state`, the extension's own rule, from its `tab`
  events); "Allow trading" on for a placing deployment; the last account
  check since it connected. Each item ok / warn / fail / unknown; ready
  when nothing fails, else the first failure and its fix. With
  `check_first` -- the host's, while a session is open or within 30 min of
  it and nothing is attached -- an account not yet read through this
  connection fails: a tab's address says signed in after Fidelity's session
  expired (10-26).
- **The sign-in and when it ends** (`signin.py`, pure). Fidelity ends a
  browser session about `SESSION_HOURS` (10.5, measured from this bridge's
  journal) after the sign-in, whatever the tab does. `SignInWatch` follows
  the tab's state through the host's ticks -- a sign-in is the tab leaving
  the sign-in page; a reconnect on the signed-in site keeps the one it had
  -- and is read back from the event journal when the host restarts. The
  Fidelity item then says "signed in since 08:41 ET; Fidelity ends the
  session about 19:11 ET", and **warns, never fails**, when that is before
  the close of a regular session still to trade. An account check that
  passes after the expected end forgets the start (the estimate was
  wrong). The status carries `sign_in: {since, expires, session_hours}`.
  It protects the regular session (09:30-16:00), where every order so far
  was placed; one sign-in cannot span a 07:00-20:00 day.
- **The extension's assisted sign-in is told, never asked for.** From
  extension 0.9.0 a person may switch on a weekday-morning press of an
  already-filled sign-in form (the extension's README). The extension
  reports each look as a `signin` event carrying one outcome word; the
  host journals it, words it itself (`signin.ASSISTED_OUTCOMES`) and tells
  apps, and keeps it from an attached trader. Nothing in the engine can
  start a sign-in, and no password or user name ever reaches it.
- **Status and events** go to the deployment's control directory, under
  `bridge/` (a `ControlInbox` of its own): `status.json` every 15 s and on
  change, `events/<day>.jsonl` kept 14 days -- connects, disconnects with
  their close codes, refusals (`connection_report`'s `last_refused`),
  sign-ins, the switch, attaches, verdicts, checks. The Live page and
  `tools/market_hours_supervisor.py` (which starts a session only on
  ready) read them.
- **The account check** (`check_connection`, queued by the Live page into
  `bridge/`'s inbox, by itself 30 and 10 minutes before each open, and --
  under `check_first` -- as soon as the extension connects and every
  `CHECK_RETRY_SECONDS` while it fails; matched to the connection it ran
  through, not by time):
  orders, positions, settled cash through a `FidelitySession` with its
  defaults -- no previews, no orders; it navigates for headers only when
  nothing is attached. `host.py` never imports the placing broker (a test
  reads the source).
- **With nothing attached** the host tells the extension it is standing
  by, and whether it is ready ("paused" within 15 minutes of an open when
  not, so the badge turns amber); the algorithm editor is pointed at the
  Live page. A taken port is retried every 30 s and reported; an edited
  `live.fidelity.bridge` restarts the bridge with it.

## Notifications for apps

The bridge tells apps what it sees, as it happens. The app this repository
ships is `fidelity-bridge-notifier-android/`, kept as if it were its own
repository. Each event is one *kind*, and `live.fidelity.bridge.notifications.events`
(or `serve --notify-events`) chooses which are sent -- all but
`order_update` by default:

- `buy`, `sell`: an order report reached filled or partly filled.
  `order_update`: accepted, cancelled or expired. `order_problem`:
  rejected, refused by the extension, or unknown.
- `engine`: a trader's status reached a new `state` -- never the host's own
  standby status (mode `"bridge"`). `session`: a second trader refused, or a
  loop detaching without having said it stopped.
- `readiness`: not ready for `READINESS_GRACE_SECONDS`, said once per cause;
  not ready within `NOT_READY_WARNING_MINUTES` of an open (critical, once per
  open); ready again after an outage that was said.
- `fidelity_signin`: signed out or no tab (critical while a session is
  open); a sign-in and when Fidelity will end it; a reminder 60, 30 and 10
  minutes before a regular open when the tab is signed out, has no
  Fidelity tab, or is on a sign-in that ends before the close (the last is
  critical); a session about to end with the market open; and what the
  extension's assisted sign-in did (`signin.py`).
  `account_check` (failed, or passed after a failure), `connected`/`disconnected` (with the close code),
  `trading_switch`, `refused` (once per address and reason per 10 min),
  `bridge` (port taken, listening again, restarting with new settings).

- **The bridge host runs it.** A session's bridge lives only as long as the
  session (and attaches rather than listens), so `connect_live` and
  `open_bridge` never start a listener. `BridgeHost` owns the
  `Notifications` hub for its life and hands it to every `BridgeServer` it
  builds (`notify_through`), so a bridge restarted with new settings keeps
  the apps' stream and its memory of what was said. It starts the
  `NotificationServer` itself (`start_notifier`); an edit to
  `live.fidelity.bridge.notifications` alone restarts only that listener,
  never the extension's connection. A listener that cannot start (no key, a
  taken port) is journaled and retried every `BIND_RETRY_SECONDS`: a phone
  never stops the bridge. `serve --notify` runs one beside a bare bridge, to
  try it out.
- **Two sources, one hub.** `BridgeServer` reports what the extension does
  (order reports through `OrderReports.add_listener`, connect, disconnect,
  the switch, the Fidelity tab, refusals) and every engine status relayed
  through it. The host adds what only it knows: readiness each tick,
  account checks, attach refusals and detaches, its own port. Deduping
  lives in the hub, across reconnects and server restarts: a sign-out
  reported again after a reconnect is not news, and readiness does not
  repeat a cause its own kind already said.
- **A listener of its own.** Its own port (8766), address lists and key,
  `FIDELITY_BRIDGE_NOTIFY_KEY` (`keygen --notify`); `build_notifier`
  refuses the extension's key. The compose `fidelity-bridge` service's host
  networking and `.env` give it both.
- **Read-only.** After the handshake an app may ask for a test notification
  (rate-limited, to it alone, never kept); everything else is ignored.
- **Same protocol design as the extension's, its own labels.**
  `fidelity-bridge-notify/v1` (`notify_protocol.py`): HMAC proofs both ways,
  then every frame sealed with `protocol.Channel`. The vectors live with the
  app (`fidelity-bridge-notifier-android/core/src/test/resources/vectors/`),
  with the list of kinds both sides check; `test_bridge_notify_protocol.py`
  reproduces them and skips when that folder is absent. The app's
  `PROTOCOL.md` is the spec.
- **Catching up.** Ids count within a *stream*, new per hub (per host run);
  the last 200 are kept. An app sends the (stream, id) it last saw and is sent
  what came after, marked `replay`. Each app has its own writer thread; one
  that falls `APP_BACKLOG` behind is let go to reconnect. A host stopping says
  `goodbye`: the app reads it as a restart.
- **Status.** Named parts: `extension` and `engine` (None between sessions)
  from `BridgeServer._publish_status`, `bridge` from the host -- readiness
  verdict and checklist, attached process, last account check, next open --
  sent when its meaning changes, its wording refreshed at most every
  `APP_STATUS_SECONDS`. Never a key, nor the bridge's address.

### The trader notifier: Alpaca deployments

An Alpaca trading loop opens no bridge (`cli.py` builds an `AlpacaBroker`
directly), so nothing above hears it. `trader_notifier.py` reads what its
trader already keeps -- `status.json`, `fills/` and `orders/` in the control
directory, and the ledger through `book.py` -- and serves it to the same app
in the same protocol and kinds. `python -m fidelity_gateway.bridge notifier`,
the compose `trader-notifier` service (`notifier` profile).

- **Which deployments:** `config/deployments.yaml` (`$VAI_DEPLOYMENTS`), at
  the paths it names -- the service mounts each volume there, read-only.
  Every Alpaca deployment with a `control_dir` by default, or `--deployment`.
  Broker, paper and symbol come from each config read as YAML, unvalidated,
  with the engine's defaults; an unreadable config falls back to the
  registry's `broker` and leaves paper unknown.
- **One `NotificationServer`, a route per deployment** (`NotifyRoute`):
  `/notifications/<id>`, and the first at `/notifications`, port 8767. Each
  route's hello carries `account` -- `{id, label, broker, paper, symbol}` --
  and the bridge host's carries Fidelity's, which is how the app colours
  itself by broker. Every hello also says its `backlog` (how many replays
  follow), so the app can show only the latest missed notification on
  reconnecting, not each.
- **`TraderWatch.poll`**, every `POLL_SECONDS` from one thread: complete new
  journal lines (`JournalTail`, by byte offset) become `buy`/`sell`
  (`target_price`, `pnl` after costs; a loss is a warning) and
  `order_update`/`order_problem` (placed, cancelled, expired, rejected -- a
  fill is the fill journal's); the loop's status words map onto the engine's
  (`trading` -> running, `buys_paused` -> paused, ...) and a change is
  `engine`; a new `last_window` is `window`; a trader going stale
  (server/live.py's rule) is `session`, once, and back again if that was
  said -- not after it said `stopped` or `disabled`. Status parts: `engine`
  (None between sessions), `trader` (its own report), `book` (every
  `BOOK_SECONDS`, and at once after a fill).
- **The first poll is a baseline:** what is already in the journals, and
  the state it finds, are history. A restarted notifier is a new stream
  with nothing kept, so nothing is told twice; what was journaled while it
  was down is missed rather than replayed.
- **Its own key,** `VAI_NOTIFIER_KEY`; `load_notifier_key` refuses
  `FIDELITY_BRIDGE_API_KEY` and `FIDELITY_BRIDGE_NOTIFY_KEY`.
- **The forecast** (`forecast_feed.py`): each deployment's status also
  carries `forecast` -- its fund's coming session: the calendar (FOMC,
  megacap earnings, CPI / jobs / PPI / PCE) and the risk report in force,
  for the app's News and Forecast pages. Relayed from the web server's own
  read routes (`/api/forecast/status`, `/api/live/risk-forecasts/reports`
  and `.../report`), **GETs only and over HTTP, never an import**: this
  package imports nothing from `research/` or `server/`, and the server is
  the forecast database's one owner. `ForecastFeed` refreshes every 60 s on
  a thread of its own, so a slow web server never holds up the journals'
  poll; a failure keeps what was read and says since when. `--web-url`
  (`$VAI_WEB_URL`, default `http://127.0.0.1:8000`: the service shares the
  host's network, where `web` publishes), `--no-forecast` to relay none.
  The app's `core/src/test/resources/vectors/forecast-part-v1.json` is the
  part's shape: `test_forecast_feed.py` makes exactly it, and the root
  `tests/test_notifier_forecast_seam.py` runs the feed against the real
  routes.
- **The algorithm** (`algorithm_feed.py`): each status also carries
  `algorithm` -- what the deployment trades now (the Live page's switch or
  the config's own: a short name, the summary, since when and why), from the
  web server's `GET /api/live/deployments/{id}`, between sessions too, on a
  thread of its own every 60 s; the trader's own report stands in before the
  first read. Who switched it is not relayed. `--no-algorithm` relays none.
  `algorithm-part-v1.json` is the part's shape (`test_algorithm_feed.py`),
  and the root `tests/test_notifier_algorithm_seam.py` runs the feed against
  the real route.
- **Read-only:** it writes nothing, holds no broker key and imports no
  broker. `ControlInbox`'s readers never create a directory, so a `:ro`
  mount is enough.

## Live trading through the bridge

`python cli.py live` with `live.broker: fidelity` gets its broker from
`live.py`'s `connect_live`:
1. Start the bridge -- or attach to the bridge host -- and wait for the extension.
2. Build a session with order endpoints allowed exactly when
   `live.fidelity.dry_run` is false.
3. Build the broker through `engine/brokers/broker_selection.build_broker`.

Prices and the market clock still come from Alpaca (a clock-only,
paper-endpoint connection). `config/fidelity_live.yaml.example` is the
template. The extension's order reports are appended to
`fidelity_order_reports.jsonl` beside the state database, which is read
back on start so a resent log is not news twice. After an ambiguous
submission, check that file and `place_test_order --check-only --bridge`,
which prints what the extension saw for each journalled order.

- **The algorithm can be changed from the extension** -- strategy, its
  parameters, `live.step`, `live.profit_target`, nothing else -- only
  when `live.fidelity.bridge.allow_algorithm_changes` is true. A change
  is validated the way a start-up is (`AlgorithmControl`), kept as
  `algorithm.json` beside the state database and laid over the YAML at
  every start (one that does not validate stops the start), and applied
  at the next tick: `cli.py` rebuilds the loop from its durable state.
- **Real orders need it all stated** in the config:
  - `dry_run: false`
  - `paper_trading: false`
  - `allowed_symbols` including `backtest.symbol`
  - a positive `max_order_value`
  - the account and its name

  `build_broker` refuses on any gap, and refuses a session that cannot
  place orders. Nothing falls back to previewing.
- **`dry_run: true` runs `--check-only` only.** A preview never fills,
  so the loop would track phantom orders forever.
- **Waits versus halts.** `FidelitySessionError` (signed out, transport
  down) and `BridgeUnavailable` (no extension, no Fidelity tab, trading
  switched off, the extension reloading) are `BrokerUnavailableError`. The loop skips that tick,
  persists what it had applied, and tries again. Only
  `AmbiguousSubmissionError` halts.
- **The snapshot is scoped to `backtest.symbol`.** The account may hold
  other investments. Reconciliation still stops on the deployment's own
  symbol held by hand.
- **Limit prices round directionally**: buys down, sells up, as
  `AlpacaBroker` does.
- **Every ticket is a limit, in every window.** On a deployment on its
  venue's windows (`live.sessions`) each order names its window
  (`session`). Outside the regular session `build_ticket` adds
  `EXTENDED_TICKET_FIELDS[session]`, empty until a pre-market and an
  after-hours ticket are captured (`docs/research/fidelity-extended-hours.md`):
  until then such an order is refused before anything is sent, and
  `session_support` says why for the Live page. `FidelityPlacingBroker.cancel_order`
  cancels by the loop's decision id (the journal's confNum), for an order
  past its time-to-live or its window's end.

## `fidelity` (the PyPI package) is not this package

`requirements-fidelity.txt` installs `fidelity-api`, which imports as
**`fidelity`**. That is why this directory is `fidelity_gateway/` and
not `fidelity/`: a top-level `fidelity/` package here shadows it, and
`recon.py` would stop being able to do

```python
from fidelity.fidelity import FidelityAutomation  # the third-party one
```

That collision is not hypothetical — it was introduced during this
split and caught by `fidelity_gateway/tests/test_fidelity_recon.py`'s
`test_the_import_path_works_against_the_really_installed_package`,
which imports in a subprocess against the really-installed package.
Do not rename this directory to `fidelity`.

## What it depends on, and what depends on it

Upward, into the engine — a deliberately thin surface:

```
engine.core.exceptions        ConfigurationError, ExecutionError
engine.core.retry_policy      AmbiguousSubmissionError
engine.core.secrets           FidelityCredentials, load_fidelity_credentials, redact_secrets
engine.execution.order_lifecycle    OrderState
engine.execution.reconciliation     BrokerSnapshot
```

Nothing here imports the backtest engine, the strategies, the server or
the warehouse — and nothing in `engine/` imports this at module scope.
`engine/brokers/broker_selection.py` is the one caller, and it imports the
concrete broker **inside** `build_broker()`, so choosing a broker never
drags Playwright into a process that only wanted Alpaca. Keep it that
way: a module-level import here would put the browser stack in the live
loop's import path.

## Playwright stays deferred

`recon.py` imports playwright **inside** `run_recon`, not at module
scope, and a test enforces it by importing the module in a subprocess
and asserting `playwright` is absent from `sys.modules`. The same
applies to `fidelity-api`. These are optional dependencies
(`requirements-fidelity.txt`); importing this package must stay cheap
and must not fail on a machine that never installed them.

## Secrets

Captures and HARs contain session tokens and account numbers. `.har`
files and `Fidelity*.json` are git-ignored, `analyze_har.py --redact`
exists for when one has to be shared, and `engine.core.secrets.redact_secrets`
is what the log path uses. Never paste a raw capture into an issue, a
commit, or a chat.
