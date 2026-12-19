---
date: "2026-06-21 12:00"
title: "How to Inspect HTTP Traffic: curl -v & DevTools"
description: "See what's really on the wire with curl -v and browser DevTools: headers, TLS, redirects, timing and preflights, without leaking the tokens they print."
---

# Seeing API Traffic: curl -v and the Network Tab

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of 2 pathways:</span> [How APIs Actually Work](https://bradpenney.io/pathways/how-apis-work){: .pathway-pill } [Debugging With Nothing But a Terminal](https://bradpenney.io/pathways/nothing-but-a-terminal){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards two-col" markdown>

    -   :material-web: __How APIs Actually Work__ — step 6 of 11

        ---

        ← [Anatomy of an HTTP Request and Response](https://cs.bradpenney.io/efficiency/web/anatomy_of_request_response/) · **you are here** · [Authentication vs Authorization in APIs](https://cs.bradpenney.io/efficiency/web/authentication_vs_authorization/) →

        [Start the pathway →](https://bradpenney.io/pathways/how-apis-work)

    -   :material-console: __Debugging With Nothing But a Terminal__ — step 7 of 20

        ---

        ← [Regular Expressions: The Formal Model](https://cs.bradpenney.io/efficiency/regular_expressions/) · **you are here** · [How Parsers Work](https://cs.bradpenney.io/efficiency/how_parsers_work/) →

        [Start the pathway →](https://bradpenney.io/pathways/nothing-but-a-terminal)

    </div>
<!-- PATHWAY_ROADMAP:END -->

Curling an API, reading the JSON, checking the status code, moving on: that's the routine. But when something's wrong (a `401` that's hard to explain, a request that "works in `curl` but not the browser," a redirect that wasn't expected), the body of the response tells you almost nothing. The answer is in the parts you usually don't look at: the headers, the handshake, the redirects, the preflight.

This page assumes basic `curl` and is about learning to **see**: using `curl` and the browser's DevTools to make the hidden parts of a request visible. It covers the diagnostic flags, a verbose transcript line by line, flags for specific layers, the browser's Network tab, and the credential leaks these tools make easy.

If the *concepts* underneath (methods, headers, status families) are fuzzy, the [Anatomy of an HTTP Request and Response](https://cs.bradpenney.io/efficiency/web/anatomy_of_request_response/) on the CS site is the companion read. Here we make those parts observable on real traffic.

## Quick Start: The Flags That Reveal Everything

Three `curl` flags turn a silent request into a full transcript, and between them they answer most "what did the API actually say?" questions without leaving the terminal.

```bash title="The diagnostic curl flags" linenums="1"
curl -v https://api.example.com/orders     # (1)!
curl -i https://api.example.com/orders     # (2)!
curl -s -o /dev/null -w '%{http_code}\n' \
     https://api.example.com/orders        # (3)!
```

1. `-v` (verbose) shows the **entire** conversation: DNS, TLS handshake, request headers sent (`>`), response headers received (`<`), then the body.
2. `-i` includes the response headers above the body: lighter than `-v` when only the response side matters.
3. `-w` (write-out) prints just the fields asked for (here only the status code), which suits scripts and health checks.

## Reading a Verbose Request, Line by Line

The power of `-v` is that it labels who said what. Lines starting with `*` are `curl`'s own notes (connection, TLS), `>` is what `curl` **sent**, and `<` is what the server **returned**. Trimmed output from `curl` 8.18, with the token redacted:

```bash title="Annotated output of curl -v" linenums="1"
$ curl -v -H "Authorization: Bearer $TOKEN" https://api.example.com/orders
* Host api.example.com:443 was resolved.     # (1)!
*   Trying 203.0.113.10:443...
* SSL connection using TLSv1.3 / TLS_AES_256_GCM_SHA384 / X25519MLKEM768 / id-ecPublicKey  # (2)!
* Server certificate:                        # (3)!
*   subject: CN=api.example.com
* using HTTP/2
> GET /orders HTTP/2                          # (4)!
> Host: api.example.com
> Authorization: Bearer <redacted>            # (5)!
>
< HTTP/2 401                                  # (6)!
< www-authenticate: Bearer error="invalid_token"  # (7)!
< content-type: application/json
<
{"error":"token expired"}                     # (8)!
```

1. DNS resolved the host, and `curl` is connecting to port 443.
2. The TLS handshake succeeded: TLS 1.3, with a hybrid post-quantum key exchange (`X25519MLKEM768`). If TLS were broken, the transcript would stop *here*, before any HTTP.
3. The certificate the server presented: useful for spotting hostname mismatches, or which hop [terminates TLS](https://networking.bradpenney.io/essentials/tls/https_for_apis/).
4. The request line `curl` sent: method, path, protocol. `curl` negotiates HTTP/2 over HTTPS when the server supports it (HTTP/2 header names arrive in lowercase).
5. The headers `curl` sent: confirm the `Authorization` header actually went out. In real output the token appears **in full**, here and again in `curl`'s HTTP/2 notes.
6. The status line: `401`, an [authentication failure](https://cs.bradpenney.io/efficiency/web/authentication_vs_authorization/).
7. The response header that explains *why*: `invalid_token`. This line is invisible without `-v` or `-i`, and it's the actual answer.
8. Only now, the body, which on its own says less than the headers did.

![Running curl -v against an endpoint that rejects an expired token, showing the full request/response transcript](../../images/terminal/curl_v_401.gif)

The body said "token expired," but the *headers* (`WWW-Authenticate`, the `401` status) told the real story. Most API debugging happens above the body, in four layers that come before it:

<figure markdown>
![The five layers of an HTTP request as curl -v shows them, each with a line from the example: 1, DNS lookup, Trying 203.0.113.10:443; 2, TLS handshake and certificate, Server certificate: CN=api.example.com; 3, the headers curl sent, marked >, such as Authorization: Bearer abc123; 4, the status and headers received, marked <, such as WWW-Authenticate: Bearer error="invalid_token", the real answer: a 401 and why; 5, the response body, {"error":"token expired"}, which is all a plain curl shows.](../../images/inspecting_http_traffic/layers.svg){ width="900" }
<figcaption>Five layers, and the answer to this 401 sits in layer four.</figcaption>
</figure>

`-v` shows every layer; a plain response only ever shows the last one.

!!! danger "Verbose output contains your credentials"

    `curl -v` prints every request header, including `Authorization` and `Cookie`, in plain text, and `--trace` writes them to a file. Redact tokens before pasting a transcript into a ticket, chat, or AI assistant, and never run `-v` in a CI job whose logs others can read. Pass tokens from a variable or a file (`-H @headers.txt`), not literally on the command line, where shell history and `ps` can see them.

## Inspecting Specific Layers

Different problems hide in different layers, so match the flag to the question:

<div class="grid cards" markdown>

-   :material-key-outline: __Confirm what you're sending__

    ---

    **Why it matters:** a common cause of "auth doesn't work" is a header that never left, often because `$TOKEN` was empty.

    ```bash title="Send and show an auth header" linenums="1"
    curl -v -H "Authorization: Bearer $TOKEN" \
         https://api.example.com/me
    ```

    Check the `>` lines: did your header actually go out, spelled correctly?

-   :material-sign-direction: __Follow redirects__

    ---

    **Why it matters:** a silent `301`/`302` can drop headers, and turns a `POST` into a `GET`.

    ```bash title="Follow and trace redirects" linenums="1"
    curl -v -L https://example.com/api
    ```

    `-L` follows redirects; `-v` shows each hop, including an `http`→`https` upgrade. `curl` drops `Authorization` when a redirect leads to a different host; `--location-trusted` overrides that, and sends the credential to whatever host the redirect names.

-   :material-send: __Send a real POST__

    ---

    **Why it matters:** reproduce a write the way the app does it.

    ```bash title="POST JSON with the right content type" linenums="1"
    curl -v https://api.example.com/orders \
      --json '{"product_id":7,"quantity":2}'
    ```

    `--json` (curl 7.82+) sends the body as a `POST` with `Content-Type: application/json` and `Accept: application/json`. Plain `-d` sends `Content-Type: application/x-www-form-urlencoded`, a common cause of a valid JSON body being rejected.

-   :material-clock-outline: __Measure the timing__

    ---

    **Why it matters:** separate slow DNS or TLS from a slow app.

    ```bash title="Break down where the time goes" linenums="1"
    curl -s -o /dev/null \
      -w 'dns:%{time_namelookup} connect:%{time_connect} tls:%{time_appconnect} ttfb:%{time_starttransfer} total:%{time_total}\n' \
      https://api.example.com/orders
    ```

    Each value is cumulative seconds since the start: name resolution, TCP connect, TLS done, first response byte (TTFB), and total. The gap between `tls` and `ttfb` is the server's own processing time.

</div>

## The Browser's Network Tab: Seeing What curl Can't

`curl` shows the request *you* construct. Some problems only exist in a real browser: most famously [CORS](https://networking.bradpenney.io/efficiency/http/cors_explained/) and the automatic requests browsers make on their own. For those, open **DevTools → Network** (F12 in the Chrome or Firefox browser).

What the Network tab shows that `curl` won't:

- **Every request the page made**, including ones your code didn't explicitly write (analytics, redirects, and crucially **`OPTIONS` preflight** requests the browser sends before cross-origin calls).
- **CORS failures**, with the blocked request marked and the missing `Access-Control-Allow-*` header named in the console.
- **The full request/response per row**: click any request to see its headers, payload, status, timing, and response, the GUI equivalent of `curl -v`.

!!! tip "The 'works in curl, fails in the browser' workflow"

    When an API works in `curl` but fails in the browser, the most common cause is [CORS](https://networking.bradpenney.io/efficiency/http/cors_explained/), a browser-only rule `curl` doesn't enforce (others are cookies withheld by `SameSite`, mixed HTTP/HTTPS content, and browser extensions). Reproduce it in the Network tab: look for a red request, check the Console for the CORS message, and look for a preceding `OPTIONS` request. Together they point to a server CORS-header problem, not a `curl`-reproducible bug. Right-click any request → **Copy as cURL** to turn a browser request back into a terminal command to iterate on.

When neither tool can see the traffic (another program's requests, a service talking to a database, or a protocol below HTTP), the next tools are an intercepting proxy such as [mitmproxy](https://mitmproxy.org/) for HTTP(S) a program sends through it, and packet capture with `tcpdump` or [Wireshark](https://www.wireshark.org/) for everything on the wire (encrypted payloads stay unreadable without the session keys).

## Why This Matters for Platform Work

Reading the full conversation pays off in three ways:

- **It collapses guesswork during incidents.** "The API is broken" becomes a precise question: did DNS resolve? did TLS negotiate? what status and headers came back? Each is one flag away, so you bisect instead of speculate.
- **It distinguishes layers fast.** `curl -v` failing at the TLS line is a certificate problem; a clean handshake but a `401` is an auth problem; a `502` is a [gateway or backend](https://networking.bradpenney.io/efficiency/api_gateways/reverse_proxies_and_gateways/) problem. The fix for a TLS error is never `-k` (`--insecure`), which turns off certificate checking and hides exactly the problem being diagnosed; point `curl` at the right CA with `--cacert` instead.
- **It bridges the front-end/back-end divide.** When a front-end dev reports a failure you can't reproduce in `curl`, the Network tab is the shared ground where you see *their* browser's view (preflights, CORS, dropped credentials) and fix the right thing.

## Common Scenarios

Three scenarios account for many of the requests worth inspecting:

=== ":material-lock-alert: Mysterious 401"

    The body just says "unauthorized." Run `curl -v` and read two things: the `>` lines (did your `Authorization` header actually send, and is it spelled right?) and the `<` `WWW-Authenticate` header (the server's reason: expired, malformed, wrong scheme). The cause is almost always in those header lines, not the body.

=== ":material-transfer: Headers vanish after a redirect"

    Auth works against the final URL but fails against the public one. `curl -v -L` reveals a `301`/`302` in between, and `curl` (like browsers) may drop the `Authorization` header when redirected to a different host. Fix the client to call the canonical URL directly, or confirm the redirect target is the same host.

=== ":material-web-cancel: Browser-only failure"

    `curl` returns `200`, the app shows an error. Open DevTools → Network, find the red request, read the Console. A CORS message plus a preceding `OPTIONS` confirms a [server-side CORS config](https://networking.bradpenney.io/efficiency/http/cors_explained/) issue, invisible to `curl` by design.

## Practice Problems

??? question "Practice Problem 1: Did the Header Send?"

    A script gets `401` from an API, but the engineer swears the token is correct. Which `curl` flag confirms whether the `Authorization` header actually left the client, and where in the output do you look?

    ??? tip "Solution"

        Use `curl -v`. In the output, look at the lines beginning with `>`: these are exactly what `curl` **sent**. If `> Authorization: Bearer ...` isn't there (or the variable expanded to empty, for example `> Authorization: Bearer`), the header never went out: the bug is client-side construction, not the token's validity. (Redact the token before sharing that output.) This separates "wrong token" from "token never sent," which look identical from the response body alone.

??? question "Practice Problem 2: TLS or Auth?"

    Two failing requests: one errors before any HTTP status appears; the other returns `403`. Using `curl -v`, how do you tell a TLS/certificate problem from an authorization problem?

    ??? tip "Solution"

        Watch *where* `curl -v` stops. A **TLS/certificate** problem fails during the handshake: `*` lines about SSL and an error appear *before* any `>` request lines or `<` status line (no HTTP happened). An **authorization** problem completes the handshake and the request fully, then returns `< HTTP/1.1 403 Forbidden`: the connection was fine, the server just refused the action. TLS fails before HTTP; `403` is HTTP working and saying "no."

??? question "Practice Problem 3: Reproducing a Browser Request"

    A front-end developer's request fails in the browser but you can't reproduce it with the `curl` command you typed by hand. What DevTools feature gets you an exact, runnable reproduction, and why does it matter?

    ??? tip "Solution"

        In DevTools → Network, right-click the failing request and choose **Copy as cURL**. This generates a `curl` command with the *exact* headers, cookies, and body the browser actually sent, which often differ from what was typed (extra headers, auth cookies, content types). That also means the copied command contains the user's live session cookie and any `Authorization` header: treat it as a credential, and strip those before pasting it anywhere shared. Running it reproduces the real request in the terminal where you can iterate with `-v`. If it now *succeeds* in `curl` but failed in the browser, that's a strong signal the issue is browser-only (typically CORS) rather than something wrong with the request itself.

## Key Takeaways

| Concept | What It Means |
| :--- | :--- |
| `curl -v` | Full transcript: DNS, TLS, sent headers (`>`), received headers (`<`), body |
| `curl -i` | Response headers above the body; lighter than `-v` |
| `curl -w` | Print just the fields you ask for (status code, timings); script-friendly |
| **Credentials in output** | `-v` and Copy as cURL include tokens and cookies; redact before sharing |
| **Never `-k`** | Fix the CA with `--cacert` instead of disabling verification |
| **Read the headers** | Most API failures are explained above the body, not in it |
| **Network tab** | Sees browser-only traffic: preflights, CORS, dropped credentials |
| **Copy as cURL** | Turn a real browser request into a terminal command you can iterate on |

Speaking `curl` is the easy part; this is about listening as well as talking. The headers, the handshake, the redirects, the preflights: they're all right there the moment `-v` gets added or the Network tab opens. Reading the whole conversation instead of just the body is what turns an API running on faith into a system that can actually be seen.

## What's Next

- **[JQ: Parsing API Responses and Logs](../jq_parsing_json.md)** — slicing the JSON bodies these requests return, straight from the terminal.
- **[Authentication vs Authorization in APIs](https://cs.bradpenney.io/efficiency/web/authentication_vs_authorization/)** — what the `401` and `403` in the transcript mean, and where each check happens.
- **[How Parsers Work](https://cs.bradpenney.io/efficiency/how_parsers_work/)** — what turns a JSON response into something a tool like `jq` can query.

---

## Further Reading

### Computer Science Fundamentals

- **[Anatomy of an HTTP Request and Response (cs.bradpenney.io)](https://cs.bradpenney.io/efficiency/web/anatomy_of_request_response/)** — the methods, headers, and status families you're inspecting.
- **[Authentication vs Authorization (cs.bradpenney.io)](https://cs.bradpenney.io/efficiency/web/authentication_vs_authorization/)** — what `401` vs `403` in the output mean.

### Networking Deep Dives

- **[CORS Explained (networking.bradpenney.io)](https://networking.bradpenney.io/efficiency/http/cors_explained/)** — the browser-only failures the Network tab reveals.
- **[HTTPS for APIs (networking.bradpenney.io)](https://networking.bradpenney.io/essentials/tls/https_for_apis/)** — the TLS handshake `curl -v` shows you.

### External Resources

- [curl documentation](https://curl.se/docs/manpage.html) — every flag, authoritative.
- [Everything curl (free book)](https://everything.curl.dev/) — the comprehensive guide by curl's author.
- [Chrome DevTools: Network features](https://developer.chrome.com/docs/devtools/network) — the Network tab in depth.
