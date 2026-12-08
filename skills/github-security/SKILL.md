---
name: github-security
description: >-
  Audit repositories and CI/CD workflows for GitHub security: secret scanning,
  .gitignore hygiene (keystores, .env, build artifacts), dependency audits,
  least-privilege tokens, signed releases, and safe PR/branch practices.
---

# GitHub Security & Release Hygiene

## 1. Pre-Commit & Pre-Push Checks
Run these checks before every commit or push:
1. **Secret & Credential Scan**:
   - Verify `.gitignore` excludes `.env*`, `*.keystore`, `*.jks`, `*.p12`, `*.pem`, `keystore.properties`, and `build/` artifacts.
   - Check `git diff --cached` for API keys (`AIza`, `ghp_`, `gho_`, `sk-`, `ya29.`), tokens, or private paths.
2. **Dependency Audit**:
   - Node/JS: `npm audit --omit=dev`
   - Python: check pinned versions and avoid unverified scripts.
3. **Signed Releases**:
   - Store signing keystores outside the repository (never commit them).
   - Publish binaries via GitHub Releases (`gh release create`) with clear release notes and version tags rather than committing large `.apk`/`.aab` files to git history.

## 2. Repository & Token Hardening
- Use fine-grained PATs or short-lived OAuth tokens scoped strictly to the needed repository.
- Enable **Secret Scanning**, **Push Protection**, and **Dependabot Alerts** in GitHub Repository → **Settings → Code security**.
- Never expose internal hostnames, private keys, or user tokens in client-side bundles or public promo repos.
