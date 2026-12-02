import requests, re, time, os, sys

FS = "http://localhost:8191/v1"
BASE = "https://www.apkmirror.com"
REL = BASE + "/apk/google-inc/android-system-webview/android-system-webview-91-0-4472-164-release/"

def log(*a):
    print(*a, flush=True)

def fs_get(url, referer=None):
    payload = {"cmd": "request.get", "url": url, "maxTimeout": 180000}
    if referer:
        payload["headers"] = {"Referer": referer}
    for i in range(2):
        try:
            r = requests.post(FS, json=payload, timeout=240)
            j = r.json()
            sol = j.get("solution") or {}
            if sol.get("response"):
                return sol["response"], sol.get("cookies", []), sol.get("url", url)
            log("FS_EMPTY", j.get("status"), str(j.get("message"))[:150])
        except Exception as e:
            log("FS_ERR", repr(e)[:150])
        time.sleep(3)
    return "", [], url

html, cookies, final_url = fs_get(REL)
log("STEP0", "len", len(html), "url", final_url[:100])
m = re.search(r"<title>(.*?)</title>", html, re.S)
log("TITLE", (m.group(1).strip()[:120] if m else "?"))
open("rel.html", "w", encoding="utf-8").write(html)

if len(html) < 5000:
    log("BLOCKED")
    sys.exit(1)

# collect candidate pages
queued = [u if u.startswith("http") else BASE + u for u in
          re.findall(r'href="(/apk/google-inc/android-system-webview/[^"#]*)"', html)]
queued = [u for u in dict.fromkeys(queued) if "android-system-webview-91-0-4472-164" in u]
log("QUEUE0", len(queued), queued[:6])

session = requests.Session()
for c in cookies:
    try:
        session.cookies.set(c["name"], c["value"], domain=c.get("domain"), path=c.get("path", "/"))
    except Exception:
        pass

visited = set()
dl_links = []
for depth in range(3):
    nxt = []
    for u in queued[:8]:
        if u in visited:
            continue
        visited.add(u)
        h, ck, fu = fs_get(u, referer=REL)
        log("STEP", depth, u[:110], "len", len(h))
        for c in ck:
            try:
                session.cookies.set(c["name"], c["value"], domain=c.get("domain"), path=c.get("path", "/"))
            except Exception:
                pass
        for l in re.findall(r'href="(/wp-content/themes/APKMirror/download\.php\?[^"]+)"', h):
            dl_links.append(l)
        if dl_links:
            break
        for l in re.findall(r'href="(/apk/google-inc/android-system-webview/[^"#]*)"', h):
            full = BASE + l
            if full not in visited and "android-system-webview-91-0-4472-164" in full:
                nxt.append(full)
        time.sleep(1)
    if dl_links or not nxt:
        break
    queued = nxt
    log("NEXT", len(queued))

log("DL_LINKS", len(dl_links))
for l in dl_links[:6]:
    log("  ", l)

if not dl_links:
    log("NO_DL_LINK")
    sys.exit(1)

for l in dl_links[:4]:
    url = BASE + l.replace("&amp;", "&")
    log("TRY_DL", url)
    try:
        r = session.get(url, timeout=600, stream=True, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36",
            "Referer": REL,
        })
        log("DL_STATUS", r.status_code, r.headers.get("Content-Type"), r.headers.get("Content-Length"))
        if r.status_code == 200:
            with open("webview.apk", "wb") as fh:
                for chunk in r.iter_content(1 << 20):
                    if chunk:
                        fh.write(chunk)
            sz = os.path.getsize("webview.apk")
            log("SAVED", sz)
            if sz > 60_000_000:
                break
    except Exception as e:
        log("DL_ERR", repr(e)[:150])
