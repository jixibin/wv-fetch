import requests, re, os, sys

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
VAR = "https://www.apkmirror.com/apk/google-inc/android-system-webview/android-system-webview-91-0-4472-164-release/android-system-webview-91-0-4472-164-7-android-apk-download/"
DL = "https://www.apkmirror.com/wp-content/themes/APKMirror/download.php?id=2444639&key=808364f0ca2622939b051bca87ca7c6d8d6aefbb"

def log(*a):
    print(*a, flush=True)

s = requests.Session()
s.headers.update({"User-Agent": UA, "Referer": VAR, "Accept": "*/*"})

r = s.get(DL, timeout=600, stream=True, allow_redirects=True)
log("STATUS", r.status_code)
log("CTYPE", r.headers.get("Content-Type"), "CLEN", r.headers.get("Content-Length"))
log("FINAL", str(r.url)[:180])

with open("bundle.apks", "wb") as fh:
    for chunk in r.iter_content(1 << 20):
        if chunk:
            fh.write(chunk)
sz = os.path.getsize("bundle.apks")
log("SAVED", sz)
if sz < 50_000_000:
    head = open("bundle.apks", "rb").read(600)
    log("HEAD", head[:400])
    sys.exit(1)
