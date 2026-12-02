import requests, re, time, os, sys

FS = "http://localhost:8191/v1"
BASE = "https://www.apkmirror.com"
REL = BASE + "/apk/google-inc/android-system-webview/android-system-webview-91-0-4472-164-release/"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

def log(*a):
    print(*a, flush=True)

def fs_get(url):
    try:
        r = requests.post(FS, json={"cmd": "request.get", "url": url, "maxTimeout": 180000}, timeout=240)
        sol = (r.json().get("solution") or {})
        return sol.get("response", ""), sol.get("cookies", [])
    except Exception as e:
        log("FS_ERR", repr(e)[:120])
        return "", []

html, cookies = fs_get(REL)
log("REL_LEN", len(html))

variants = list(dict.fromkeys(re.findall(
    r'href="(/apk/google-inc/android-system-webview/android-system-webview-91-0-4472-164-release/[^"#]*android-apk-download/)"', html)))
log("VARIANTS", len(variants))

sess = requests.Session()
sess.headers.update({"User-Agent": UA})
for c in cookies:
    try:
        sess.cookies.set(c["name"], c["value"], domain=c.get("domain"), path=c.get("path", "/"))
    except Exception:
        pass

best = None
for v in variants:
    url = BASE + v
    h, ck = fs_get(url)
    for c in ck:
        try:
            sess.cookies.set(c["name"], c["value"], domain=c.get("domain"), path=c.get("path", "/"))
        except Exception:
            pass
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    title = t.group(1).strip() if t else "?"
    m = re.search(r'class="[^"]*downloadButton[^"]*"\s+href="([^"]+)"', h)
    if not m:
        m = re.search(r'href="([^"]*download/\?key=[^"]+)"', h)
    sz = re.search(r'downloadButtonSubtitle">([^<]+)<', h)
    log("VAR", v.rstrip('/').split('/')[-1], "|", title[:100], "|", (sz.group(1).strip() if sz else "?"))
    if m and "arm64-v8a + arm-v7a" in title and "Android 5.0+" in title:
        best = (url, BASE + m.group(1).replace("&amp;", "&"), title, sz.group(1).strip() if sz else "?")
        log("MATCH", title[:80])
        break
    time.sleep(1)

if not best:
    log("NO_ARM64_MATCH")
    sys.exit(1)

log("BEST_TITLE", best[2][:100])
log("BEST_SIZE", best[3])
log("BEST_URL", best[1][:160])

try:
    r = sess.get(best[1], headers={"Referer": best[0], "Accept": "*/*"}, timeout=900, stream=True, allow_redirects=True)
    log("DL", r.status_code, r.headers.get("Content-Type"), r.headers.get("Content-Length"))
    with open("webview.apk", "wb") as fh:
        for chunk in r.iter_content(1 << 20):
            if chunk:
                fh.write(chunk)
    sz = os.path.getsize("webview.apk")
    log("SAVED", sz)
    if sz < 60_000_000:
        log("TOO_SMALL")
        sys.exit(1)
except Exception as e:
    log("DL_ERR", repr(e)[:200])
    sys.exit(1)
