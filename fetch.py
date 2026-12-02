import re, time, sys, os, json

# ---------- Part 1: archive.org probe ----------
try:
    import requests
    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0"
    r = s.get("https://archive.org/advancedsearch.php",
              params={"q": '"android system webview"', "fl[]": ["identifier", "title"],
                      "rows": 40, "page": 1, "output": "json"}, timeout=60)
    docs = r.json().get("response", {}).get("docs", [])
    print("ARCHIVE_HITS", len(docs), flush=True)
    for d in docs[:40]:
        print("  ID", d.get("identifier"), "|", str(d.get("title"))[:100], flush=True)
except Exception as e:
    print("ARCHIVE_ERR", repr(e)[:150], flush=True)

# ---------- Part 2: APKMirror via stealth browser ----------
from playwright.sync_api import sync_playwright

BASE = "https://www.apkmirror.com"
REL = BASE + "/apk/google-inc/android-system-webview/android-system-webview-91-0-4472-164-release/"

def log(*a):
    print(*a, flush=True)

STEALTH_JS = """
Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
Object.defineProperty(navigator, 'languages', {get: () => ['en-US','en']});
Object.defineProperty(navigator, 'plugins', {get: () => [1,2,3,4,5]});
window.chrome = {runtime: {}, app: {isInstalled: false}};
const origQuery = window.navigator.permissions.query;
window.navigator.permissions.query = (p) => p.name === 'notifications'
  ? Promise.resolve({state: Notification.permission}) : origQuery(p);
"""

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=False,
        args=["--no-sandbox", "--disable-blink-features=AutomationControlled",
              "--disable-dev-shm-usage", "--start-maximized"]
    )
    ctx = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        viewport={"width": 1366, "height": 900},
        locale="en-US",
        accept_downloads=True,
    )
    ctx.add_init_script(STEALTH_JS)
    pg = ctx.new_page()

    urls = [REL]
    dl_found = None
    visited = set()

    for stage in range(4):
        new = []
        for u in urls[:6]:
            if u in visited:
                continue
            visited.add(u)
            try:
                pg.goto(u, wait_until="domcontentloaded", timeout=60000)
            except Exception as e:
                log("GOTO_ERR", repr(e)[:150])
                continue
            for _ in range(20):
                t = pg.title()
                if "Just a moment" not in t and "Attention" not in t:
                    break
                time.sleep(3)
            log("STAGE", stage, "TITLE", pg.title()[:90], "URL", pg.url[:120])
            html = pg.content()
            if stage == 0:
                open("rel.html", "w", encoding="utf-8").write(html)
            for l in re.findall(r'href="([^"]*download\.php\?[^"]*)"', html):
                dl_found = l
                log("DL_LINK", l)
                break
            if dl_found:
                break
            for l in pg.eval_on_selector_all("a", "els=>els.map(e=>e.href)"):
                if "android-system-webview" in l and ("/download" in l or l.rstrip("/").endswith("-release")):
                    new.append(l)
            time.sleep(3)
        if dl_found or not new:
            break
        urls = new
        log("NEXT", len(urls), urls[:5])

    if dl_found:
        if dl_found.startswith("/"):
            dl_found = BASE + dl_found
        dl_found = dl_found.replace("&amp;", "&")
        log("DOWNLOADING", dl_found)
        try:
            with pg.expect_download(timeout=180000) as di:
                pg.goto(dl_found, timeout=120000)
            d = di.value
            d.save_as("webview91.apk")
            log("SAVED_DOWNLOAD", os.path.getsize("webview91.apk"))
        except Exception as e:
            log("EXPECT_DOWNLOAD_FAIL", repr(e)[:200])
            try:
                resp = ctx.request.get(dl_found, timeout=180000)
                body = resp.body()
                log("STATUS", resp.status, resp.headers.get("content-type"), len(body))
                if len(body) > 5_000_000:
                    open("webview91.apk", "wb").write(body)
                    log("SAVED_REQ", len(body))
            except Exception as e2:
                log("REQ_FAIL", repr(e2)[:200])
    else:
        log("NO_LINK")

    browser.close()
