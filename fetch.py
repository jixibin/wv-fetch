import requests, re, os, sys, json

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
FS = "http://localhost:8191/v1"
DL = "https://www.apkmirror.com/wp-content/themes/APKMirror/download.php?id=2444639&key=808364f0ca2622939b051bca87ca7c6d8d6aefbb"

def log(*a):
    print(*a, flush=True)

# 1) guess R2
for cand in ["https://downloadr2.apkmirror.com/wp-content/uploads/2021/07/86/60f1078161a3b.apk",
             "https://downloadr2.apkmirror.com/wp-content/uploads/2021/07/17/60f1078161a3b.apk"]:
    try:
        r = requests.head(cand, timeout=20, headers={"User-Agent": UA}, allow_redirects=True)
        log("R2", cand.split('/')[-1], r.status_code, r.headers.get("Content-Length"))
    except Exception as e:
        log("R2_ERR", repr(e)[:80])

# 2) flaresolverr on download.php
for cmd in ["request.get"]:
    try:
        r = requests.post(FS, json={"cmd": cmd, "url": DL, "maxTimeout": 180000}, timeout=240)
        j = r.json()
        log("FS_STATUS", j.get("status"), str(j.get("message"))[:150])
        sol = j.get("solution") or {}
        log("FS_URL", str(sol.get("url"))[:250])
        log("FS_RESP_LEN", len(sol.get("response") or ""))
        log("FS_STATUS_CODE", sol.get("status"))
        cookies = sol.get("cookies") or []
        log("COOKIES", len(cookies))
        final = sol.get("url") or ""
        if "downloadr2" in final or final.endswith(".apk"):
            r2 = requests.get(final, timeout=900, stream=True, headers={"User-Agent": UA})
            log("R2_GET", r2.status_code, r2.headers.get("Content-Type"), r2.headers.get("Content-Length"))
            with open("bundle.apks", "wb") as fh:
                for chunk in r2.iter_content(1 << 20):
                    if chunk:
                        fh.write(chunk)
            log("SAVED", os.path.getsize("bundle.apks"))
    except Exception as e:
        log("FS_ERR", repr(e)[:200])
