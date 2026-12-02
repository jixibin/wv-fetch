import requests, re, time, os, sys

FS = "http://localhost:8191/v1"
BASE = "https://www.apkmirror.com"
VAR = BASE + "/apk/google-inc/android-system-webview/android-system-webview-91-0-4472-164-release/android-system-webview-91-0-4472-164-android-apk-download/"

def log(*a):
    print(*a, flush=True)

def fs_get(url):
    try:
        r = requests.post(FS, json={"cmd": "request.get", "url": url, "maxTimeout": 180000}, timeout=240)
        sol = (r.json().get("solution") or {})
        return sol.get("response", ""), sol.get("cookies", [])
    except Exception as e:
        log("FS_ERR", repr(e)[:150])
        return "", []

html, cookies = fs_get(VAR)
log("LEN", len(html))
open("variant.html", "w", encoding="utf-8").write(html)

m = re.search(r"<title>(.*?)</title>", html, re.S)
log("TITLE", (m.group(1).strip()[:120] if m else "?"))

# 找所有带 download 的 href
hrefs = re.findall(r'href="([^"]*)"', html)
dls = [h for h in hrefs if "download" in h.lower()]
log("HREF_WITH_DOWNLOAD", len(dls))
for h in dict.fromkeys(dls)[:15] if False else list(dict.fromkeys(dls))[:15]:
    log("   ", h[:200])

# 找 data 属性
for pat in [r'data-[a-z-]*url="([^"]+)"', r'data-[a-z-]*="([^"]*download[^"]*)"']:
    mm = re.findall(pat, html)
    if mm:
        log("DATA_ATTR", pat[:20], list(dict.fromkeys(mm))[:8])

idx = html.lower().find("download.php")
log("IDX_download.php", idx)
if idx > 0:
    log(html[max(0, idx - 300):idx + 400])

# 找 apk 文件大小/版本信息
for pat in [r'(arm64-v8a[^<]{0,60})', r'(\d+\.\d+ MB)', r'(\(\d[\d,]+ bytes\))']:
    mm = list(dict.fromkeys(re.findall(pat, html)))
    if mm:
        log("INFO", pat[:15], mm[:6])
