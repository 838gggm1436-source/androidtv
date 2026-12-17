import subprocess, re, os

def sh(c):
    return subprocess.run(c, shell=True, capture_output=True, text=True, errors="replace").stdout

def clean(t):
    t = re.sub(r"(https?://)[^\s\"'<>]+", r"\1<HIDDEN>", t)
    return re.sub(r"""(?i)((?:password|passwd|username|token|secret|api_?key)\w*["']?\s*[:=]\s*)(["'])[^"'\n]+\2""", r"\1\2***\2", t)

KEY = re.compile(r"subtitle|caption|libass|sub-|font|aspect|resize|zoom|crop|fill.{0,8}screen|seek", re.I)
EXT = (".kt",".java",".xml",".c",".cc",".cpp",".h",".hpp",".rs",".go",".py",".js",".ts",".tsx",".dart",".qml",".lua",".gradle",".kts",".toml",".patch",".diff",".cmake")
files = sh("git ls-files -co --exclude-standard").splitlines()

found = []
for f in files:
    if f.startswith(("build/","dist/","third_party/")) or not f.endswith(EXT) or f == "collect_subs.py" or not os.path.isfile(f):
        continue
    text = open(f, errors="replace").read()
    score = len(KEY.findall(text)) + 50 * len(KEY.findall(f))
    if score:
        found.append((score, f, text))
found.sort(reverse=True)

out = ["### GIT\n" + sh("git log --oneline -15; git status -s")]
out.append("### FILES\n" + "\n".join(f for f in files if not f.startswith("third_party/")))
out.append("### MATCHES\n" + "\n".join(f"{s}  {f}" for s, f, _ in found))

size = 0
for s, f, text in found:
    if len(text) > 60000:
        L = text.splitlines()
        keep = sorted({j for i, l in enumerate(L) if KEY.search(l) for j in range(max(0,i-8), min(len(L),i+9))})
        text = "\n".join(f"{j+1}: {L[j]}" for j in keep)[:100000]
    if size + len(text) > 600000:
        continue
    size += len(text)
    out.append(f"\n===== {f} =====\n{text}")

open("subs_report.txt", "w").write(clean("\n".join(out)))
print("OK:", os.path.getsize("subs_report.txt") // 1024, "KB")
