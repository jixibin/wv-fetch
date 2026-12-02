import cloudscraper, re, time, sys, os

BASE = "https://www.apkmirror.com"
REL = BASE + "/apk/google-inc/android-system-webview/android-system-webview-91-0-4472-164-release/"

s = cloudscraper.create_scraper(browser={'browser':'chrome','platform':'windows','desktop':True})
s.headers.update({'Accept-Language':'en-US,en;q=0.9'})

def get(u, **kw):
    for i in range(4):
        try:
            r = s.get(u, timeout=90, **kw)
            print(f"GET {u} -> {r.status_code} {len(r.content)}", flush=True)
            return r
        except Exception as e:
            print("ERR", repr(e)[:200], flush=True)
            time.sleep(4)
    return None

r = get(REL)
if not r:
    print("NO RESPONSE")
    sys.exit(1)
open("rel.html", "w", encoding="utf-8").write(r.text)
m = re.search(r"<title>(.*?)</title>", r.text, re.S)
print("TITLE:", (m.group(1).strip() if m else "?")[:200], flush=True)
print("CHALLENGE:" , ("cf-browser-verification" in r.text) or ("Just a moment" in r.text), flush=True)

seen = set()
queue = [REL]
found = None
for depth in range(6):
    nxt = []
    for u in queue:
        if u in seen:
            continue
        seen.add(u)
        rr = r if u == REL else get(u if u.startswith("http") else BASE + u)
        if not rr or rr.status_code != 200:
            continue
        html = rr.text
        mm = re.findall(r'href="(/wp-content/themes/APKMirror/download\.php\?[^"]+)"', html)
        if mm:
            found = mm[0]
            print("FOUND_DL", found, flush=True)
            break
        for l in re.findall(r'href="(/apk/google-inc/android-system-webview/[^"#]*)"', html):
            if l not in seen and "android-system-webview" in l:
                nxt.append(l)
        time.sleep(2)
    if found:
        break
    queue = nxt[:10]
    print("DEPTH", depth, "next", len(queue), flush=True)
    if not queue:
        break

if found:
    url = BASE + found.replace("&amp;", "&")
    r2 = s.get(url, timeout=180, allow_redirects=True)
    print("DL", r2.status_code, r2.headers.get("Content-Type"), len(r2.content), flush=True)
    if len(r2.content) > 5_000_000:
        open("webview91.apk", "wb").write(r2.content)
        print("SAVED", len(r2.content), flush=True)
    else:
        open("dl_result.html", "wb").write(r2.content)
        print("TOO_SMALL", flush=True)
else:
    print("NOT_FOUND", flush=True)
