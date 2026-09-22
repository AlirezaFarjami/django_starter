# Nginx, HTTPS and certificate renewal

Complete after [server hardening](server-hardening.md). Scope: host Nginx in
front of a loopback-bound application, optionally behind a CDN. Examples use
Ubuntu apt packages; keep one Certbot installation/scheduler per server.

## 1. Inventory both TLS connections

Behind a CDN, the browser connects to the **edge**, and the CDN separately
connects to the **origin**. A browser padlock does not prove the origin
certificate is valid or renewable. Configure HTTPS to the origin with
certificate/hostname verification as well as HTTPS at the edge.

List every web, API, staging, legacy and auxiliary hostname. Record its public
DNS records, CDN origin address/port, forwarded Host, TLS SNI, Nginx vhost and
certificate lineage. Check public DNS separately from the server's resolver;
publish AAAA only when that IPv6 route actually works.

Use managed certificates covering the explicit hostnames. A wildcard is an
option when needed, but Let's Encrypt requires DNS-01 for wildcard issuance;
use an automated DNS plugin with appropriately scoped credentials. A manually
copied certificate, or a manual DNS challenge with no automation, does not
establish unattended renewal. [Challenge types](https://letsencrypt.org/docs/challenge-types/).

The worked example serves Django at `example.com` and `api.example.com`, with
`www.example.com` redirecting to the apex. All three must resolve to routes
that reach this server. Omit names that do not belong to this deployment; add
other services only after validating their own routes. If a separate frontend
owns the apex, use its actual upstream there instead of the Django port below.

## 2. Install and back up

```bash
sudo apt update
sudo apt install -y nginx certbot
sudo systemctl enable --now nginx

tls_backup=$(sudo mktemp -d /var/backups/nginx-tls.XXXXXX)
sudo cp -a /etc/nginx "$tls_backup/nginx"
if sudo test -d /etc/letsencrypt; then
    sudo cp -a /etc/letsencrypt "$tls_backup/letsencrypt"
fi
printf 'Private backup: %s\n' "$tls_backup"

sudo install -d -m 755 /var/www/acme/.well-known/acme-challenge
```

Save the printed backup path in the deployment record. Keep private keys and
ACME account material on the server in protected backups, never in Git.
When backing up a single enabled-site symlink, also snapshot its actual target;
copying just the symlink is not an immutable configuration backup.

Inspect the effective includes with `sudo nginx -T`. Ubuntu commonly includes
`/etc/nginx/sites-enabled/*`: `.orig`, `.bak` and `.disabled` files in that
directory can still be loaded. Store backups elsewhere. Review the full output
locally because configuration may contain secrets; do not paste it into tickets.

## 3. Bootstrap certificate validation without requiring a certificate

Create `/etc/nginx/snippets/acme-webroot.conf` with this content:

```nginx
location ^~ /.well-known/acme-challenge/ {
    root /var/www/acme;
    default_type text/plain;
    try_files $uri =404;
}
```

For a **new** deployment, create `/etc/nginx/sites-available/app.conf`:

```nginx
server {
    listen 80;
    server_name example.com www.example.com api.example.com;
    include /etc/nginx/snippets/acme-webroot.conf;

    # Only validation is available until the HTTPS application is ready.
    location / { return 503; }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/app.conf /etc/nginx/sites-enabled/app.conf
sudo nginx -t && sudo systemctl reload nginx
```

On an existing server, merge the ACME location into the existing vhosts instead
of replacing working application routes with this bootstrap block. Resolve any
duplicate names before continuing. Do not configure certificate paths that do
not exist yet.

At the CDN, make this path reach the same webroot without caching, authentication,
browser challenges, or application rewrites. HTTP-01 starts on public port 80.
If the edge forces HTTPS before the origin has a certificate, use a temporary
path-specific HTTP origin route, or automated DNS-01. Do not disable origin TLS
verification across the whole site to make issuance succeed.

Create a unique non-secret probe and compare its exact body through **every**
public hostname from a machine outside the origin:

```bash
tls_probe="acme-preflight-$(date -u +%Y%m%dT%H%M%SZ)-$(openssl rand -hex 4)"
printf 'Probe filename and expected body: %s\n' "$tls_probe"
printf '%s\n' "$tls_probe" | sudo tee "/var/www/acme/.well-known/acme-challenge/$tls_probe" >/dev/null
for tls_host in example.com www.example.com api.example.com; do
    printf '\n%s\n' "$tls_host"
    curl --fail --show-error --location --max-redirs 5 --max-time 20 \
        "http://$tls_host/.well-known/acme-challenge/$tls_probe"
done
```

If probing from another terminal, copy the printed filename/body there. A 200
with homepage HTML is a failure; expect the exact probe body. Compare a failing
public request with the origin's HTTP route, run on the server:

```bash
curl --fail --resolve example.com:80:127.0.0.1 \
    "http://example.com/.well-known/acme-challenge/$tls_probe"
```

Origin success plus public failure calls for checking the CDN's host/port/path
route or WAF. Do not assume that passing the apex proves `www`, API, staging or
webmail validation. Keep unrelated failing services out of a working
certificate's issuance group and record their renewal blocker explicitly.

## 4. Test issuance, then obtain a managed certificate

Replace `ops@example.com` with the project's real certificate contact. Run the
staging test first; it does not install a production certificate:

```bash
sudo certbot certonly --webroot -w /var/www/acme \
    --cert-name example-com-origin \
    -d example.com -d www.example.com -d api.example.com \
    --email ops@example.com --agree-tos --non-interactive --dry-run

# Run only after the staging test succeeds.
sudo certbot certonly --webroot -w /var/www/acme \
    --cert-name example-com-origin \
    -d example.com -d www.example.com -d api.example.com \
    --email ops@example.com --agree-tos --non-interactive

sudo certbot certificates
sudo openssl x509 -in /etc/letsencrypt/live/example-com-origin/fullchain.pem \
    -noout -dates -ext subjectAltName
```

Confirm the issued certificate covers **all** of the intended names. A new
subdomain needs coverage before enabling its HTTPS vhost. Keep separate
certificate groups where hosts have independent DNS, routing or ownership.
Do not repeatedly retry production issuance while a validation route is broken.

## 5. Activate HTTPS with deliberate routing

Replace the bootstrap `app.conf` with the following, adjusting upstream ports.
The HTTP API redirect uses 308 to preserve the request method; API clients
should use HTTPS directly, especially when sending credentials.

```nginx
server {
    listen 80;
    server_name example.com www.example.com;
    include /etc/nginx/snippets/acme-webroot.conf;
    location / { return 301 https://example.com$request_uri; }
}

server {
    listen 80;
    server_name api.example.com;
    include /etc/nginx/snippets/acme-webroot.conf;
    location / { return 308 https://api.example.com$request_uri; }
}

server {
    listen 443 ssl;
    server_name example.com;
    ssl_certificate /etc/letsencrypt/live/example-com-origin/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/example-com-origin/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    include /etc/nginx/snippets/acme-webroot.conf;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}

server {
    listen 443 ssl;
    server_name www.example.com;
    ssl_certificate /etc/letsencrypt/live/example-com-origin/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/example-com-origin/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    include /etc/nginx/snippets/acme-webroot.conf;
    location / { return 301 https://example.com$request_uri; }
}

server {
    listen 443 ssl;
    server_name api.example.com;
    ssl_certificate /etc/letsencrypt/live/example-com-origin/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/example-com-origin/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    include /etc/nginx/snippets/acme-webroot.conf;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

Keep redirects inside `location /`: a server-level `return` runs before location
selection and overrides the ACME exception. Use explicit redirecting names;
wildcard or dot-prefixed server names can capture service subdomains. Legacy
domains need their own certificate and explicit redirect vhosts following the
same pattern. [Nginx processing order](https://nginx.org/en/docs/http/ngx_http_rewrite_module.html)
and [server names](https://nginx.org/en/docs/http/server_names.html).

For a CDN deployment, the template assumes HTTPS from edge to origin, preserved
Host/SNI and a canonical public HTTPS route. The Nginx-to-Django hop can be HTTP
over loopback. This starter trusts `X-Forwarded-Proto`: Nginx must overwrite it,
and Django's port must not be publicly reachable. If using HTTP between CDN and
origin, design trusted scheme handling explicitly; blindly trusting a client's
forwarded header can bypass security checks or cause redirect loops.
[Django proxy-header requirements](https://docs.djangoproject.com/en/6.0/ref/settings/#secure-proxy-ssl-header).

Set the project's `ALLOWED_HOSTS` and HTTPS CORS/CSRF origins. Keep secure cookies
and SSL redirect enabled once TLS is ready. Review the starter's one-year HSTS
with `includeSubDomains` before first exposure: every affected subdomain needs
working HTTPS. Test the container health check under these settings too; its
local HTTP request must not get redirected to an HTTPS port the container lacks.
For that internal-only probe, send an allowed Host and `X-Forwarded-Proto: https`
to the loopback application socket, as the trusted proxy does. Keep the
application port inaccessible from the public network.

Exclude `/admin/`, `/panel/`, authentication and user-specific responses from
CDN shared caching. Verify cookie handling and `private`/`no-store` behavior with
the actual CDN rather than assuming `Vary: Cookie` is honored.

```bash
sudo nginx -t && sudo systemctl reload nginx
sudo systemctl is-active nginx
```

## 6. Prove unattended renewal and service reload

Create `/etc/letsencrypt/renewal-hooks/deploy/reload-nginx`:

```sh
#!/bin/sh
set -eu
/usr/sbin/nginx -t -q
/usr/bin/systemctl reload nginx
```

```bash
sudo chmod 755 /etc/letsencrypt/renewal-hooks/deploy/reload-nginx
sudo systemctl enable --now certbot.timer
sudo certbot certificates
sudo certbot renew --dry-run --run-deploy-hooks
sudo systemctl list-timers certbot.timer --no-pager
```

Check that every expected lineage is listed and simulated, and that hooks exit
successfully. An active timer with zero managed certificates renews nothing.
Never install the untrusted staging certificate in a live vhost. Keep the ACME
locations and edge exceptions after removing the test probe.
[Certbot webroot and renewal](https://eff-certbot.readthedocs.io/en/stable/using.html).

Monitor renewal failures and both edge/origin certificate expiry independently;
route alerts to an actual operator. A 14-day expiry alert can use:

```bash
sudo openssl x509 -in /etc/letsencrypt/live/example-com-origin/fullchain.pem \
    -noout -checkend 1209600
sudo journalctl -u certbot.service --since '7 days ago' --no-pager
```

Repeat the expiry check for every lineage, including auxiliary services. Public
TLS monitoring alone normally observes the CDN's certificate, not the origin's.

## 7. Verify the live path, then record rollback

Run the origin check **on the server**, with normal certificate verification:

```bash
curl --fail --resolve api.example.com:443:127.0.0.1 \
    https://api.example.com/api/v1/health/
```

From another network, check the public health endpoint and a real website path:

```bash
curl --fail https://api.example.com/api/v1/health/
curl --silent --show-error --dump-header - --output /dev/null \
    'https://www.example.com/a-real-page?probe=1&source=check'
curl --silent --show-error --location --max-redirs 5 --output /dev/null \
    --write-out '%{http_code} %{url_effective} hops=%{num_redirects}\n' \
    'https://www.example.com/a-real-page?probe=1&source=check'
```

Expect the intended final hostname, preserved path/query and no loop. Check
service subdomains separately. Test from more than one region; distinguish
DNS, TCP, TLS, HTTP and application failures instead of treating all as Nginx
errors. For public indexable sites, also fetch root `robots.txt` and a
representative page in Search Console's live test. Nginx and the app must have
one agreed owner of the robots response; an exact Nginx location shadows the
application route. Robots fetch failures can affect crawling; successful fetch
does not guarantee indexing. [Google robots handling](https://developers.google.com/crawling/docs/robots-txt/robots-txt-spec).

Keep a private post-validation backup alongside the pre-change backup. Record
the exact vhost files/symlink targets and certificate paths changed. To roll back
an existing deployment, restore only those configuration files, validate, and
reload; preserve newly issued managed certificates and renewal records unless
their removal is specifically needed. On a fresh server, rollback may instead
mean disabling its new, explicitly named site and restoring the previous sites.

Before restoring an old certificate path, check it:

```bash
sudo openssl x509 -in /path/to/previous/fullchain.pem -noout -checkend 0
```

Refuse an expired-certificate rollback. Also verify hostname coverage and the
chain; an unexpired certificate for another hostname is not a usable fallback.
Prefer a known-good configuration referencing the current managed lineage.
Do not revoke/delete old certificates during the initial cutover.

Archive the exact temporary probe file outside the webroot after validation.
Retain the hostname inventory, test results, backup location, renewal scheduler,
monitoring owner and rollback commands in the project's deployment record.
