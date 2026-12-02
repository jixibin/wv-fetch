import requests, json

s = requests.Session()
s.headers["User-Agent"] = "Mozilla/5.0"

for q in ['"91.0.4472.164"', '"android system webview" arm64', '"webview" "arm64-v8a"', '"WebViewGoogle" arm64']:
    try:
        r = s.get("https://archive.org/advancedsearch.php",
                  params={"q": q, "fl[]": ["identifier", "title"], "rows": 30, "output": "json"}, timeout=60)
        docs = r.json().get("response", {}).get("docs", [])
        print("QUERY", q, "->", len(docs), flush=True)
        for d in docs:
            print("   ", d.get("identifier"), "|", str(d.get("title"))[:90], flush=True)
    except Exception as e:
        print("QERR", q, repr(e)[:100], flush=True)

print("\n=== ITEM FILE SIZES ===", flush=True)
for ident in ["com-google-android-webview-93-0-4577-62-20260723",
              "com-google-android-webview-87-0-4280-101-20260920",
              "com-google-android-webview-81-0-4044-138-20260601",
              "com-google-android-webview-112-0-5615-135-20260920"]:
    try:
        m = s.get("https://archive.org/metadata/" + ident, timeout=60).json()
        for f in m.get("files", []):
            if f.get("name", "").lower().endswith(".apk"):
                print(ident, "|", f["name"], "|", f.get("size"), flush=True)
    except Exception as e:
        print("ERR", ident, repr(e)[:100], flush=True)
