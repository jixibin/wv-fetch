import requests, os, sys

s = requests.Session()
s.headers["User-Agent"] = "Mozilla/5.0"

ident = "com-google-android-webview-81-0-4044-138-20260601"
name = "Android System WebView_81.0.4044.138.apk"

url = "https://archive.org/download/" + ident + "/" + requests.utils.quote(name)
print("DOWNLOAD", url, flush=True)
r = s.get(url, timeout=900, stream=True)
r.raise_for_status()
with open("webview.apk", "wb") as fh:
    for chunk in r.iter_content(1 << 20):
        if chunk:
            fh.write(chunk)
print("SAVED", os.path.getsize("webview.apk"), flush=True)
