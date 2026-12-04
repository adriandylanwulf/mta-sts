# MTA-STS for adriandylanwulf.de

This repository contains the MTA Strict Transport Security (MTA-STS) policy published at:

- https://mta-sts.adriandylanwulf.de/.well-known/mta-sts.txt

The site is intentionally static. It does not use a framework, database, server-side runtime, analytics, cookies, or application dependencies.

## Architecture

- **Source and version control:** GitHub (`main` branch)
- **Static hosting:** Cloudflare Pages
- **DNS:** managed by the existing external DNS provider
- **Mail infrastructure:** managed separately; this project only publishes the MTA-STS policy

The GitHub repository can remain private. Cloudflare Pages can deploy it through the GitHub integration when the Cloudflare GitHub App has access to this repository. The published policy URL itself must be publicly reachable over HTTPS.

## Cloudflare Pages deployment

Create a Pages project and connect this repository:

| Setting | Value |
| --- | --- |
| Project name | `adw-mta-sts` |
| Production branch | `main` |
| Framework preset | None |
| Build command | Leave empty |
| Build output directory | `.` |
| Root directory | Repository root |

This is a static site: no build step is required. Cloudflare Pages serves the files in the repository root.

After the first successful deployment, add the custom domain:

`mta-sts.adriandylanwulf.de`

Complete the DNS record requested by Cloudflare at the existing DNS provider. For a Pages custom domain on an external DNS provider, this is normally a CNAME to the exact `*.pages.dev` hostname shown by Cloudflare. Do not change the domain's nameservers for this project.

Wait until Cloudflare reports the custom domain as active and its TLS certificate as ready before publishing or changing the MTA-STS discovery TXT record.

## Policy file

The policy is stored at:

`/.well-known/mta-sts.txt`

The current file lists Google Workspace MX hostnames. **Before enabling or changing enforcement, verify that every listed hostname matches the domain's currently published MX infrastructure and that all receiving MX hosts support SMTP STARTTLS with a publicly trusted certificate.** Do not add sending services or outbound SMTP hosts here; MTA-STS covers inbound delivery to this domain.

The policy currently uses `mode: enforce` and `max_age: 259200` (3 days). Keep enforcement only while the listed MX hosts are correct and tested.

## Updating the policy safely

1. Edit `.well-known/mta-sts.txt` and commit the change to `main`.
2. Wait for the Cloudflare Pages deployment to finish.
3. Fetch and verify the exact public URL over HTTPS. It must return HTTP 200 without a redirect and contain the complete policy.
4. Only after the new policy is live, update the DNS TXT record at `_mta-sts.adriandylanwulf.de` with a new `id`.
5. Use a new unique ID whenever the policy content changes. Keep the TXT record unchanged if the policy itself has not changed.

Example discovery record (the ID below is illustrative; use your own new value when publishing a changed policy):

```dns
_mta-sts.adriandylanwulf.de TXT "v=STSv1; id=YYYYMMDDHHMMSS"
```

## Validation

Check the policy endpoint:

```bash
curl -sS -D - https://mta-sts.adriandylanwulf.de/.well-known/mta-sts.txt
```

Expected: HTTP 200, no redirect, and the complete plain-text policy.

Check the discovery record:

```bash
dig TXT _mta-sts.adriandylanwulf.de
```

Also validate the published configuration with an MTA-STS checker and periodically review TLS reporting.

## Standards

- [RFC 8461 — SMTP MTA Strict Transport Security (MTA-STS)](https://www.rfc-editor.org/rfc/rfc8461)
- [RFC 8460 — SMTP TLS Reporting](https://www.rfc-editor.org/rfc/rfc8460)
- [Cloudflare Pages documentation](https://developers.cloudflare.com/pages/)

## License

The original template was created by [Julian Pawlowski](https://github.com/jpawlowski) and is licensed under the MIT License. See [LICENSE.md](LICENSE.md) in the upstream template for the original license terms.
