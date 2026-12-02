import requests, re, time, os, sys, json, zipfile
from curl_cffi import requests as creq

FS = "http://localhost:8191/v1"
BASE = "https://www.apkmirror.com"
REL = BASE + "/apk/google-inc/android-system-webview/android-system-webview-91-0-4472-164-release/"
VAR = BASE + "/apk/google-inc/android-system-webview/android-system-webview-91-0-4472-164-release/android-system-webview-91-0-4472-164-7-android-apk-download/"

def log(*a):
    print(*a, flush=True)

def fs_get(url):
    r = requests.post(FS, json={"cmd": "request.get", "url": url, "maxTimeout": 180000}, timeout=240)
    sol = (r.json().get("solution") or {})
    return sol.get("response", ""), sol.get("cookies", []), sol.get("userAgent", ""), sol.get("url", url)

html, cookies, ua, final = fs_get(VAR)
log("VAR_LEN", len(html), "UA", ua[:60])
t = re.search(r"<title>(.*?)</title>", html, re.S)
log("TITLE", (t.group(1).strip()[:110] if t else "?"))

m = re.search(r'class="[^"]*downloadButton[^"]*"\s+href="([^"]+)"', html)
if not m:
    m = re.search(r'href="([^"]*download/\?key=[^"]+)"', html)
if not m:
    log("NO_BUTTON")
    sys.exit(1)

dl = BASE + m.group(1).replace("&amp;", "&")
log("DL_URL", dl[:180])

for imp in ["chrome120", "chrome110", "chrome104"]:
    try:
        sess = creq.Session(impersonate=imp)
        for c in cookies:
            try:
                sess.cookies.set(c["name"], c["value"], domain=c.get("domain"), path=c.get("path", "/"))
            except Exception:
                pass
        headers = {"Referer": final, "Accept": "*/*"}
        if ua:
            headers["User-Agent"] = ua
        r = sess.get(dl, headers=headers, timeout=900, stream=True, allow_redirects=True)
        log("TRY", imp, r.status_code, r.headers.get("Content-Type"), r.headers.get("Content-Length"))
        if r.status_code == 200:
            with open("bundle.apks", "wb") as fh:
                for chunk in r.iter_content(1 << 20):
                    if chunk:
                        fh.write(chunk)
            sz = os.path.getsize("bundle.apks")
            log("SAVED", sz)
            if sz > 50_000_000:
                break
            os.remove("bundle.apks")
    except Exception as e:
        log("ERR", imp, repr(e)[:150])

if os.path.exists("bundle.apks") and os.path.getsize("bundle.apks") > 50_000_000:
    try:
        z = zipfile.ZipFile("bundle.apks")
        names = z.namelist()
        log("ZIP_ENTRIES", len(names))
        for n in names[:20]:
            log("   ", n, z.getinfo(n).file_size)
        z.extractall("apks")
        z.close()
        log("EXTRACTED")
    except Exception as e:
        log("ZIP_ERR", repr(e)[:150])
else:
    log("DL_FAILED")
    sys.exit(1)
