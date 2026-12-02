import requests, time

s = requests.Session()
s.headers["User-Agent"] = "Mozilla/5.0"

seen = {}
for q in ['webview', 'title:(android webview)', 'title:(WebViewGoogle)']:
    for page in [1, 2]:
        try:
            r = s.get("https://archive.org/advancedsearch.php",
                      params={"q": q, "fl[]": ["identifier", "title"],
                              "rows": 100, "page": page, "output": "json"}, timeout=60)
            docs = r.json().get("response", {}).get("docs", [])
            for d in docs:
                seen[d["identifier"]] = d.get("title", "")
            if len(docs) < 100:
                break
        except Exception as e:
            print("SEARCH_ERR", q, page, repr(e)[:80], flush=True)

print("TOTAL_ITEMS", len(seen), flush=True)

ids = [i for i in seen if "webview" in i.lower() or "webview" in str(seen[i]).lower()]
print("WEBVIEW_ITEMS", len(ids), flush=True)

cands = []
for ident in ids:
    try:
        m = s.get("https://archive.org/metadata/" + ident, timeout=30).json()
        for f in m.get("files", []):
            n = f.get("name", "")
            if not n.lower().endswith(".apk"):
                continue
            try:
                sz = int(f.get("size", 0) or 0)
            except Exception:
                sz = 0
            if sz > 30_000_000:
                cands.append((sz, ident, n))
    except Exception as e:
        pass
    time.sleep(0.05)

cands.sort(reverse=True)
print("BIG_CANDIDATES", len(cands), flush=True)
for sz, ident, n in cands[:40]:
    print(sz, "|", ident, "|", n, flush=True)
