
import os
import zipfile
from pathlib import Path

ROOT = Path(".")
OUTPUT = "androidtv_security_audit.zip"

EXTENSIONS = {
    ".kt", ".java", ".xml", ".gradle", ".kts",
    ".properties", ".js", ".ts", ".json",
    ".html", ".css", ".md", ".yml", ".yaml",
    ".toml", ".sql"
}

IMPORTANT_NAMES = {
    "wrangler.toml",
    "wrangler.json",
    "manifest.json",
    "build.gradle",
    "settings.gradle",
    "gradle.properties",
}

EXCLUDED_DIRS = {
    ".git", ".gradle", ".idea", ".vscode",
    "build", "node_modules", "dist", "out",
    ".next", ".cache", "target"
}

SENSITIVE_NAMES = {
    ".env", ".env.local", ".env.production",
    "secrets.properties", "keystore.properties",
    "local.properties"
}

MAX_FILE_SIZE = 500_000

KEYWORDS = (
    "login", "auth", "token", "cloudflare",
    "worker", "api", "session", "security",
    "verify", "activation", "license",
    "password", "request", "retrofit",
    "okhttp", "network", "interceptor"
)

def is_sensitive(path):
    name = path.name.lower()

    if name in SENSITIVE_NAMES:
        return True

    if name.endswith((".jks", ".keystore", ".p12", ".pem")):
        return True

    return False

def should_include(path):
    if is_sensitive(path):
        return False

    if path.suffix.lower() in EXTENSIONS:
        return True

    if path.name.lower() in IMPORTANT_NAMES:
        return True

    return False

files = []

for current, dirs, filenames in os.walk(ROOT):
    dirs[:] = [
        d for d in dirs
        if d not in EXCLUDED_DIRS
    ]

    for filename in filenames:
        path = Path(current) / filename

        if path.name == OUTPUT:
            continue

        if not should_include(path):
            continue

        try:
            if path.stat().st_size > MAX_FILE_SIZE:
                continue
        except OSError:
            continue

        files.append(path)

with zipfile.ZipFile(
    OUTPUT, "w", zipfile.ZIP_DEFLATED
) as archive:

    report = []

    for path in files:
        relative = path.relative_to(ROOT)

        try:
            archive.write(path, relative)
            report.append(str(relative))
        except Exception:
            pass

    archive.writestr(
        "AUDIT_FILE_LIST.txt",
        "\n".join(report)
    )

print("=" * 45)
print("Security collection completed")
print("=" * 45)
print("Files collected:", len(report))
print("Output:", OUTPUT)

for f in report:
    if any(k in f.lower() for k in KEYWORDS):
        print("[IMPORTANT]", f)

print("\nUpload the ZIP file for security review.")
