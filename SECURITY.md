# Security Policy

## Upstream `via-align` Binary Hardening Notice
Conjecture Lab integrates [anthropics/via-align](https://github.com/anthropics/via-align) for fast protein structure alignment. As documented by upstream, `via-align` is compiled without stack protector, FORTIFY, or PIE for maximum throughput, and does not verify third-party structure files or prebuilt indexes against tampering.

- **Always** run `via-align` on untrusted `.pdb` / `.cif` files, downloaded tables, or prebuilt databases inside an isolated sandbox or container.
- Delete `search-index*` and `prepared/` from untrusted databases and regenerate with `via-align createindex`.

## Secrets & Credentials
- Never commit `.env`, API keys, or personal tokens. Only `.env.example` is tracked.
- Receipt JSON files committed to `network/receipts/` are permanently public under `CC-BY-4.0`. Do not include private URLs, credentials, or sensitive patient/clinical data.

## Reporting a Vulnerability
Please open a GitHub Security Advisory (private vulnerability reporting) on the repository instead of posting a public issue.
