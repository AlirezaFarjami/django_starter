# New server infrastructure

Use these runbooks when provisioning an Ubuntu server for a project based on
this starter. Replace example domains, operator email and upstream ports with
the project's actual deployment. These documents are reusable setup guidance;
they contain no production credentials or assumptions about one CDN vendor.

## Order

1. [Server hardening](server-hardening.md): operating-system access, firewall,
   security updates, and application-port exposure.
2. Deploy the application with the production settings and required environment
   variables. Check the project's health endpoint locally.
3. [Nginx, HTTPS and certificate renewal](nginx-https-cdn.md): hostname inventory,
   CDN/origin routing, initial issuance, canonical redirects and tested renewal.
4. Run the handoff checks below and save the project's deployment record.

## Handoff

- Every served hostname has an intentional vhost and matching unexpired origin
  certificate; the public CDN certificate is verified separately.
- `nginx -t` succeeds without conflicting-server-name warnings. Backup files
  are outside directories included by Nginx.
- Certbot lists every intended managed certificate, the renewal scheduler is
  active, and `renew --dry-run --run-deploy-hooks` succeeds for all of them.
- Website redirects preserve paths and queries; API/service subdomains keep
  their own routing. Health checks and authenticated flows work through HTTPS.
- Temporary validation files are removed, while the ACME locations remain for
  renewal. Any CDN allowlist or challenge-path exception is documented.
- Private/admin responses are excluded from CDN shared caching; staging has
  the project's intended access controls.
- For public indexable websites, robots and representative pages are reachable
  from multiple networks and pass a Google Search Console live fetch test.
- A timestamped private backup, exact file-level rollback steps, and monitoring
  for certificate expiry and failed renewal are recorded.

Record hostname → DNS/CDN route → origin port → Nginx vhost → certificate lineage
for the new server. Include auxiliary services such as webmail: a successful
main-site certificate does not prove that every subdomain can renew.
