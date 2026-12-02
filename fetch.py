import requests, re, time, os, sys, json
from curl_cffi import requests as creq

FS = "http://localhost:8191/v1"
BASE = "https://www.apkmirror.com"
VAR = BASE + "/apk/google-inc/android-system-webview/android-system-webview-91-0-4472-164-release/android-system-webview-91-0-4472-164-7-android-apk-download/"

def log(*a):
    print(*a, flush=True)

def fs_get(url):
    r = requests.post(FS, json={"cmd": "request.get", "url": url, "maxTimeout": 180000}, timeout=240)
    sol = (r.json().get("solution") or {})
    return sol.get("response", ""), sol.get("cookies", []), sol.get("userAgent", ""), sol.get("url", url)

html, cookies, ua, final = fs_get(VAR)
log("VAR_LEN", len(html))
m = re.search(r'class="[^"]*downloadButton[^"]*"\s+href="([^"]+)"', html)
if not m:
    m = re.search(r'href="([^"]*download/\?key=[^"]+)"', html)
if not m:
    log("NO_BUTTON"); sys.exit(1)
dl = BASE + m.group(1).replace("&amp;", "&")
log("DL_URL", dl[:200])

sess = creq.Session(impersonate="chrome120")
for c in cookies:
    try:
        sess.cookies.set(c["name"], c["value"], domain=c.get("domain"), path=c.get("path", "/"))
    except Exception:
        pass

headers = {"Referer": final, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"}
if ua:
    headers["User-Agent"] = ua

r = sess.get(dl, headers=headers, timeout=300, allow_redirects=True)
log("MID_STATUS", r.status_code, r.headers.get("Content-Type"), len(r.content), "final", str(r.url)[:160])
body = r.text
open("mid.html", "w", encoding="utf-8").write(body)

# 直接在 meta / a / script 里找真实文件
cands = []
cands += re.findall(r'https://d\.apkmirror\.com/[^\s"\'<>]+', body)
cands += re.findall(r'https?://[^\s"\'<>]*\.apk[^\s"\'<>]*', body)
cands += re.findall(r'href="([^"]*(?:download|\\.apk)[^"]*)"', body)
cands = list(dict.fromkeys(cands))
log("CANDS", len(cands))
for c in cands[:12]:
    log("   ", c[:200])

idx = body.lower().find("download")
log("SNIPPET", body[max(0, idx - 200): idx + 600].replace("\n", " ")[:800])

file_url = None
for c in cands:
    if "d.apkmirror.com" in c or c.rstrip("/").endswith(".apk"):
        file_url = c if c.startswith("http") else BASE + c
        break

if not file_url:
    log("NO_FILE_URL"); sys.exit(1)

log("FILE_URL", file_url[:200])
r2 = sess.get(file_url, headers={"Referer": dl, "User-Agent": ua or "Mozilla/5.0"}, timeout=900, stream=True, allow_redirects=True)
log("FILE_STATUS", r2.status_code, r2.headers.get("Content-Type"), r2.headers.get("Content-Length"))
with open("bundle.apks", "wb") as fh:
    for chunk in r2.iter_content(1 << 20):
        if chunk:
            fh.write(chunk)
sz = os.path.getsize("bundle.apks")
log("SAVED", sz)
if sz < 50_000_000:
    log("TOO_SMALL")
    sys.exit(1)
