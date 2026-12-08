#!/usr/bin/env python3
"""
Zero-dependency Multi-Language Pre-Change & Pre-Commit Security Scanner.
Supports Python, Java/Kotlin, .NET/C#, React/TypeScript/JavaScript/Node, and Go.
Checks:
  1. Hardcoded secrets & credentials
  2. Language-specific injection, RCE, XSS, deserialization & TLS bypasses
  3. Weak cryptography & missing input/transport validation
  4. Optional dependency vulnerability & stable-version audits (--audit)
  5. Blast-radius impact from .agent/knowledge-graph.json (--target <relpath>)
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

IGNORE_DIRS = {
    ".git",
    "node_modules",
    ".expo",
    "dist",
    "build",
    ".gradle",
    ".kotlin",
    "coverage",
    "__pycache__",
    ".next",
    "release",
    "bin",
    "obj",
    "vendor",
    ".agent",
}

EXT_LANG = {
    ".py": "PYTHON",
    ".js": "JS_TS_REACT",
    ".jsx": "JS_TS_REACT",
    ".ts": "JS_TS_REACT",
    ".tsx": "JS_TS_REACT",
    ".mjs": "JS_TS_REACT",
    ".cjs": "JS_TS_REACT",
    ".java": "JAVA_KOTLIN",
    ".kt": "JAVA_KOTLIN",
    ".cs": "DOTNET",
    ".go": "GO",
}

# (rule_id, severity, langs, regex, message)
RULES: list[tuple[str, str, set[str], re.Pattern[str], str]] = [
    # Secrets (All languages)
    ("SEC-AWS-KEY", "CRITICAL", {"ANY"}, re.compile(r"AKIA[0-9A-Z]{16}"), "Hardcoded AWS Access Key ID"),
    ("SEC-GOOGLE-KEY", "CRITICAL", {"ANY"}, re.compile(r"AIza[0-9A-Za-z\-_]{35}"), "Hardcoded Google API Key"),
    ("SEC-GH-TOKEN", "CRITICAL", {"ANY"}, re.compile(r"(?:ghp|gho|ghu|ghs)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"), "Hardcoded GitHub token"),
    ("SEC-PRIVATE-KEY", "CRITICAL", {"ANY"}, re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"), "Hardcoded private key material"),
    ("SEC-OPENAI-KEY", "CRITICAL", {"ANY"}, re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"), "Possible hardcoded API secret key"),
    ("SEC-HARDCODED-PASS", "HIGH", {"ANY"}, re.compile(r"""(?i)\b(?:password|passwd|secret_key|api_secret|client_secret)\s*[:=]\s*['"][^'"]{6,}['"]"""), "Possible hardcoded password or secret"),

    # Python
    ("PY-EVAL-EXEC", "HIGH", {"PYTHON"}, re.compile(r"\b(?:eval|exec)\s*\("), "Dynamic code execution via eval()/exec()"),
    ("PY-PICKLE", "HIGH", {"PYTHON"}, re.compile(r"\bpickle\.(?:loads|load)\s*\("), "Unsafe pickle deserialization"),
    ("PY-YAML-LOAD", "HIGH", {"PYTHON"}, re.compile(r"\byaml\.load\s*\((?!.*Loader\s*=\s*yaml\.SafeLoader)"), "Unsafe yaml.load() without SafeLoader"),
    ("PY-SHELL-TRUE", "HIGH", {"PYTHON"}, re.compile(r"\bsubprocess\.[a-zA-Z_]+\(.*shell\s*=\s*True"), "Command injection risk via subprocess(..., shell=True)"),
    ("PY-OS-SYSTEM", "MEDIUM", {"PYTHON"}, re.compile(r"\bos\.system\s*\("), "Avoid os.system(); use subprocess.run([...], shell=False)"),
    ("PY-SQL-FMT", "HIGH", {"PYTHON"}, re.compile(r"""(?i)f['"](?:SELECT|INSERT|UPDATE|DELETE)\b.*\{"""), "Possible SQL injection via f-string"),

    # React / TypeScript / JavaScript / Node
    ("JS-EVAL", "HIGH", {"JS_TS_REACT"}, re.compile(r"\b(?:eval|new\s+Function)\s*\("), "Dynamic code execution via eval()/new Function()"),
    ("JS-XSS-DANGEROUS", "HIGH", {"JS_TS_REACT"}, re.compile(r"dangerouslySetInnerHTML|\.innerHTML\s*="), "Potential DOM XSS via raw HTML injection"),
    ("JS-CHILD-EXEC", "MEDIUM", {"JS_TS_REACT"}, re.compile(r"(?:\bchild_process\.exec(?:Sync)?|(?<!\.)\bexecSync)\s*\("), "Shell command execution; prefer execFile/spawn with arg array"),
    ("JS-TLS-BYPASS", "CRITICAL", {"JS_TS_REACT"}, re.compile(r"rejectUnauthorized\s*:\s*false|NODE_TLS_REJECT_UNAUTHORIZED\s*=\s*['\"]0['\"]"), "TLS certificate verification disabled"),

    # Java / Kotlin
    ("JAVA-RUNTIME-EXEC", "HIGH", {"JAVA_KOTLIN"}, re.compile(r"Runtime\.getRuntime\(\)\.exec\s*\("), "Command execution via Runtime.exec(); validate/sanitize arguments"),
    ("JAVA-SQL-CONCAT", "HIGH", {"JAVA_KOTLIN"}, re.compile(r"""(?i)(?:executeQuery|executeUpdate|rawQuery)\s*\([^)]*\+"""), "Possible SQL injection via string concatenation"),
    ("JAVA-TLS-TRUSTALL", "CRITICAL", {"JAVA_KOTLIN"}, re.compile(r"ALLOW_ALL_HOSTNAME_VERIFIER|TrustAllCerts|setHostnameVerifier\s*\(\s*\(\s*_\s*,\s*_\s*\)\s*->\s*true"), "TLS hostname/certificate verification bypassed"),
    ("JAVA-WORLD-READ", "HIGH", {"JAVA_KOTLIN"}, re.compile(r"MODE_WORLD_READABLE|MODE_WORLD_WRITEABLE"), "Deprecated world-readable/writable file mode"),

    # .NET / C#
    ("NET-SQL-CONCAT", "HIGH", {"DOTNET"}, re.compile(r"""(?i)new\s+SqlCommand\s*\([^)]*\+"""), "Possible SQL injection in SqlCommand; use parameterized queries"),
    ("NET-BINARY-FORMATTER", "CRITICAL", {"DOTNET"}, re.compile(r"\bBinaryFormatter\b"), "Insecure BinaryFormatter deserialization"),
    ("NET-TLS-BYPASS", "CRITICAL", {"DOTNET"}, re.compile(r"ServerCertificateValidationCallback\s*=\s*.*=>\s*true"), "TLS certificate validation bypassed"),
    ("NET-HTML-RAW", "HIGH", {"DOTNET"}, re.compile(r"Html\.Raw\s*\("), "Potential XSS via Html.Raw()"),

    # Go
    ("GO-TLS-SKIP", "CRITICAL", {"GO"}, re.compile(r"InsecureSkipVerify\s*:\s*true"), "TLS certificate verification disabled (InsecureSkipVerify)"),
    ("GO-EXEC-SH", "HIGH", {"GO"}, re.compile(r"""exec\.Command\s*\(\s*["'](?:sh|bash)["']\s*,\s*["']-c["']"""), "Shell execution via sh -c; pass binary & args directly"),
    ("GO-SQL-SPRINTF", "HIGH", {"GO"}, re.compile(r"""(?i)fmt\.Sprintf\s*\(\s*["'](?:SELECT|INSERT|UPDATE|DELETE)\b"""), "Possible SQL injection via fmt.Sprintf; use parameterized queries"),
    ("GO-TEMPLATE-HTML", "MEDIUM", {"GO"}, re.compile(r"template\.HTML\s*\("), "Unescaped template.HTML usage; verify input sanitization"),

    # Weak crypto / insecure HTTP (All languages)
    ("CRYPTO-WEAK-HASH", "MEDIUM", {"ANY"}, re.compile(r"""(?i)\b(?:md5|sha1)\s*\(|\bMessageDigest\.getInstance\s*\(\s*["'](?:MD5|SHA-1)["']"""), "Weak hash (MD5/SHA-1); use SHA-256 or Argon2/bcrypt for passwords"),
    ("NET-INSECURE-HTTP", "LOW", {"ANY"}, re.compile(r"""http://(?!(?:localhost|127\.0\.0\.1|10\.0\.2\.2|192\.168\.|schemas\.android\.com|www\.w3\.org|maven\.google\.com|dl\.google\.com))"""), "Cleartext http:// URL; prefer https://"),
]


def scan_files(root: Path) -> list[dict]:
    findings: list[dict] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS)
        for fname in sorted(filenames):
            p = Path(dirpath) / fname
            rel = p.relative_to(root).as_posix()
            ext = p.suffix.lower()
            lang = EXT_LANG.get(ext)
            if not lang and fname not in {".env", ".env.local", "AndroidManifest.xml"}:
                continue
            if p.name == "security_scan.py":
                continue
            try:
                lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
            except OSError:
                continue

            for idx, line in enumerate(lines, start=1):
                for rule_id, severity, langs, pattern, message in RULES:
                    if "ANY" not in langs and lang not in langs:
                        continue
                    if pattern.search(line):
                        findings.append(
                            {
                                "rule": rule_id,
                                "severity": severity,
                                "file": rel,
                                "line": idx,
                                "message": message,
                            }
                        )
    return findings


def run_dependency_audits(root: Path) -> list[dict]:
    audits: list[dict] = []
    if (root / "package.json").exists() and shutil.which("npm"):
        res = subprocess.run(
            ["npm", "audit", "--omit=dev", "--json"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=30,
        )
        try:
            data = json.loads(res.stdout or "{}")
            vulns = data.get("metadata", {}).get("vulnerabilities", {})
            audits.append({"ecosystem": "npm", "status": "checked", "vulnerabilities": vulns})
        except json.JSONDecodeError:
            audits.append({"ecosystem": "npm", "status": f"exit {res.returncode}"})

    if (root / "requirements.txt").exists() and shutil.which("pip"):
        out = subprocess.run(
            ["pip", "list", "--outdated", "--format=json"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=20,
        )
        audits.append({"ecosystem": "python", "outdated_preview": (out.stdout or "").strip()[:400]})

    if (root / "go.mod").exists() and shutil.which("go"):
        audits.append({"ecosystem": "go", "status": "go.mod detected (run govulncheck ./...)"})

    if list(root.glob("*.csproj")) and shutil.which("dotnet"):
        res = subprocess.run(
            ["dotnet", "list", "package", "--vulnerable"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=30,
        )
        audits.append({"ecosystem": "dotnet", "output": (res.stdout or "").strip()[:400]})

    return audits


def get_blast_radius(root: Path, target_rel: str) -> list[str]:
    kg_path = root / ".agent" / "knowledge-graph.json"
    if not kg_path.exists():
        return []
    try:
        kg = json.loads(kg_path.read_text(encoding="utf-8"))
        return kg.get("nodes", {}).get(target_rel, {}).get("imported_by", [])
    except Exception:
        return []


def main():
    parser = argparse.ArgumentParser(description="Multi-language security & impact scanner.")
    parser.add_argument("--path", default=".", help="Project root to scan")
    parser.add_argument("--target", default=None, help="Relative file path to check blast radius")
    parser.add_argument("--audit", action="store_true", help="Run ecosystem dependency/version audits")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    root = Path(args.path).resolve()
    findings = scan_files(root)
    audits = run_dependency_audits(root) if args.audit else []
    impacted = get_blast_radius(root, args.target) if args.target else []

    crit_high = [f for f in findings if f["severity"] in {"CRITICAL", "HIGH"}]

    if args.json:
        print(
            json.dumps(
                {
                    "project": root.name,
                    "total_findings": len(findings),
                    "blocking_findings": len(crit_high),
                    "findings": findings,
                    "audits": audits,
                    "impacted_callers": impacted,
                },
                indent=2,
            )
        )
    else:
        print(f"=== Security Scan: {root.name} ===")
        print(f"Findings: {len(findings)} total ({len(crit_high)} CRITICAL/HIGH)")
        for f in findings[:40]:
            print(f"  [{f['severity']}] {f['rule']} {f['file']}:{f['line']} — {f['message']}")
        if impacted:
            print(f"Blast radius for {args.target} (imported_by): {', '.join(impacted)}")
        for a in audits:
            print(f"Dependency audit ({a['ecosystem']}): {a}")

    sys.exit(1 if crit_high else 0)


if __name__ == "__main__":
    main()
