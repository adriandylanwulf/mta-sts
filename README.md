# MTA-STS for adriandylanwulf.de

Public MTA Strict Transport Security (MTA-STS) policy endpoint for **adriandylanwulf.de**, hosted as a static site with GitHub Pages.

- **Policy URL:** https://mta-sts.adriandylanwulf.de/.well-known/mta-sts.txt
- **Project website:** https://mta-sts.adriandylanwulf.de/
- **Source:** https://github.com/adriandylanwulf/mta-sts

## Purpose

MTA-STS allows sending mail servers to discover and enforce a policy for secure SMTP delivery to this domain. The policy requires STARTTLS and a valid publicly trusted certificate when connecting to the MX hosts listed in the policy.

This repository publishes the policy file only. It does not host mailboxes, process email, relay messages, or configure Google Workspace itself.

## Hosting architecture

| Component | Responsibility |
| --- | --- |
| GitHub repository | Public source of truth and version history |
| GitHub Pages | Static HTTPS hosting |
| External DNS provider | DNS records for the domain and mail |
| Google Workspace | Mail service and inbound MX infrastructure |

No Cloudflare Pages, server-side application, database, build framework, analytics, tracking scripts, cookies, or external frontend dependencies are required.

## GitHub Pages configuration

In **Settings → Pages**, configure:

| Setting | Value |
| --- | --- |
| Source | Deploy from a branch |
| Branch | `main` |
| Folder | `/(root)` |
| Custom domain | `mta-sts.adriandylanwulf.de` |
| Enforce HTTPS | Enabled once the certificate is ready |

The repository must be public when using GitHub Free. GitHub Pages publishes the static content from the repository root; no build command is needed.

The root-level `CNAME` file is set to the custom hostname. Keep it in the repository.

## DNS configuration

Keep DNS at the existing DNS provider. Do not change nameservers for GitHub Pages.

After configuring the custom domain in GitHub Pages, create the DNS record requested by GitHub. For this subdomain, GitHub Pages normally uses:

| Type | Host / Name | Target |
| --- | --- | --- |
| CNAME | `mta-sts` | `adriandylanwulf.github.io` |

Use the exact target shown in GitHub's Pages instructions if GitHub displays a different value. Remove conflicting A, AAAA, or CNAME records for the same hostname. Do not proxy the record through a CDN.

Wait until GitHub Pages reports the custom domain as configured and the TLS certificate is ready. Then enable **Enforce HTTPS**.

## Current MTA-STS policy

The policy file is `/.well-known/mta-sts.txt`. It currently contains the five legacy Google Workspace MX hostnames:

- `ASPMX.L.GOOGLE.COM`
- `ALT1.ASPMX.L.GOOGLE.COM`
- `ALT2.ASPMX.L.GOOGLE.COM`
- `ALT3.ASPMX.L.GOOGLE.COM`
- `ALT4.ASPMX.L.GOOGLE.COM`

The current policy is `mode: enforce` with `max_age: 259200` (3 days).

**Important:** Google Workspace also documents `smtp.google.com` as the MX target for newer setups. The legacy `ASPMX` hostnames remain supported. The MTA-STS `mx` entries must match the MX records actually published in public DNS for this domain. Do not change the policy based solely on a generic example. Verify the live MX records first.

MTA-STS applies to inbound SMTP delivery. Do not list outbound SMTP submission servers or unrelated mail-security services.

## MTA-STS discovery record

The policy is discovered through a TXT record at `_mta-sts.adriandylanwulf.de`.

Example format:

```dns
_mta-sts.adriandylanwulf.de.  TXT  "v=STSv1; id=YYYYMMDDHHMMSS"
```

The example ID is a placeholder. Use the ID already published in DNS unless the policy content changes. When the policy content changes, publish the new policy first, verify it is live, and then update the TXT record with a new unique ID.

## Safe change procedure

1. Confirm the currently published MX records with authoritative/public DNS lookup.
2. Edit `.well-known/mta-sts.txt` only when the MX infrastructure or policy needs to change.
3. Commit the change to `main`.
4. Wait for the GitHub Pages deployment to complete.
5. Verify the exact HTTPS policy URL returns HTTP 200, without a redirect, and contains the complete plain-text policy.
6. Only then update the `_mta-sts` TXT record with a new ID.
7. Confirm STARTTLS and publicly trusted certificate validity for every listed MX host.
8. Monitor TLS reports delivered to the configured TLS-RPT address.

Do not enable or retain `mode: enforce` unless the listed MX hosts and their certificates have been verified. If an MX host is removed or changed, update the policy before the old infrastructure is retired.

## Validation

Policy endpoint:

```bash
curl -sS -D - https://mta-sts.adriandylanwulf.de/.well-known/mta-sts.txt
```

DNS discovery record:

```bash
dig +short TXT _mta-sts.adriandylanwulf.de
```

Published MX records:

```bash
dig +short MX adriandylanwulf.de
```

The policy endpoint must be publicly reachable over HTTPS and return the policy as plain text. The policy URL is not the GitHub repository URL; it is the custom domain configured in GitHub Pages.

## Standards and documentation

- [RFC 8461 — SMTP MTA Strict Transport Security (MTA-STS)](https://www.rfc-editor.org/rfc/rfc8461)
- [RFC 8460 — SMTP TLS Reporting](https://www.rfc-editor.org/rfc/rfc8460)
- [Google Workspace — Set up MX records](https://knowledge.workspace.google.com/admin/domains/set-up-mx-records-for-google-workspace)
- [GitHub Pages — Custom domains](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site)
- [GitHub Pages — HTTPS](https://docs.github.com/en/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https)

## License

This project is based on the [MTA-STS template by Julian Pawlowski](https://github.com/jpawlowski/mta-sts.template). See [LICENSE.md](LICENSE.md).
