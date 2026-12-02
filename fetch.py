import requests, os, sys

CANDS = [
    "AndroidSystemWebView_95.0.4638.74_2026-03-27",
    "com-google-android-webview-93-0-4577-62-20260723",
    "com-google-android-webview-87-0-4280-101-20260920",
    "com-google-android-webview-81-0-4044-138-20260601",
]

s = requests.Session()
s.headers["User-Agent"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"

got = None
for ident in CANDS:
    try:
        m = s.get("https://archive.org/metadata/" + ident, timeout=60).json()
        files = m.get("files", [])
        print("ITEM", ident, "files", len(files), flush=True)
        apks = []
        for f in files:
            n = f.get("name", "")
            try:
                sz = int(f.get("size", 0) or 0)
            except Exception:
                sz = 0
            print("   ", n, sz, f.get("format"), flush=True)
            if n.lower().endswith(".apk") and sz > 20_000_000:
                apks.append((sz, n))
        apks.sort(reverse=True)
        if apks:
            sz, n = apks[0]
            url = "https://archive.org/download/" + ident + "/" + requests.utils.quote(n)
            print("DOWNLOAD", url, sz, flush=True)
            r = s.get(url, timeout=600, stream=True)
            r.raise_for_status()
            with open("webview.apk", "wb") as fh:
                for chunk in r.iter_content(1 << 20):
                    if chunk:
                        fh.write(chunk)
            got = os.path.getsize("webview.apk")
            print("SAVED", got, flush=True)
            break
    except Exception as e:
        print("ERR", ident, repr(e)[:150], flush=True)

if not os.path.exists("webview.apk"):
    print("FAILED_ALL", flush=True)
    sys.exit(1)
