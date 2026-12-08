---
name: security-guard
description: >-
  Pre-change and pre-commit multi-language security scanner and GitHub hygiene
  gate for Python, Java/Kotlin, .NET/C#, React, TypeScript, Node, and Go. Scans
  for secrets, injection, XSS, weak crypto, insecure TLS, dependency/stable-version
  issues, and Knowledge Graph blast radius before editing or committing.
---

# Security Guard (Pre-Change & Pre-Commit Gate)

Run this skill **before editing sensitive code** and **before every commit or release**.

## 1. Pre-Change Security & Impact Scan
Before modifying code, scan the repository and inspect affected callers:

```bash
python3 ~/.gemini/config/skills/security-guard/scripts/security_scan.py \
  --path "<project_root>" \
  --target "<relative_file_path>" \
  --audit
```

- **Secrets & Keys**: Blocks hardcoded AWS, Google, GitHub, OpenAI keys, private keys, or passwords.
- **Language Vulnerabilities**:
  - **Python**: `eval`/`exec`, `pickle.loads`, unsafe `yaml.load`, `subprocess(..., shell=True)`, SQL f-strings.
  - **React / TypeScript / Node**: `eval`, `new Function`, `dangerouslySetInnerHTML`, `innerHTML`, `child_process.exec`, `rejectUnauthorized: false`.
  - **Java / Kotlin**: `Runtime.exec`, SQL string concatenation, `TrustAllCerts` / `ALLOW_ALL_HOSTNAME_VERIFIER`, `MODE_WORLD_READABLE`.
  - **.NET / C#**: `SqlCommand` string concatenation, `BinaryFormatter`, `ServerCertificateValidationCallback => true`, `Html.Raw`.
  - **Go**: `InsecureSkipVerify: true`, `exec.Command("sh", "-c", ...)`, `fmt.Sprintf` SQL, `template.HTML`.
- **Stable Versions & Dependency Audit** (`--audit`): Runs `npm audit --omit=dev`, `pip list --outdated`, `dotnet list package --vulnerable`, or flags `go.mod` for `govulncheck`.

## 2. Security Validation Checklist
1. **Input Validation**: Validate and type-check all external inputs (API payloads, file paths, URLs, SQL parameters) at system boundaries.
2. **Parameterized Queries**: Never concatenate user input into SQL, shell commands, or HTML.
3. **Least-Privilege Storage**: Store tokens/secrets in OS keystores (`expo-secure-store`, Keychain, Secrets Manager)—never in `.env` committed to git or plaintext logs.
4. **GitHub & Release Hygiene**:
   - Ensure `.gitignore` excludes `.env*`, `*.keystore`, `*.jks`, `*.p12`, `keystore.properties`, and `build/` directories.
   - Publish signed binaries via GitHub Releases (`gh release create`), never inside git commit history.

## 3. Block & Fix Policy
If `security_scan.py` exits with code `1` (`CRITICAL` or `HIGH` findings), **do not commit** until each finding is fixed or explicitly verified as a safe test fixture, and log any recurring pitfall via `self-improve`.
