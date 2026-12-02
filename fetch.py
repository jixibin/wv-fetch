import undetected_chromedriver as uc
import time, os, shutil, re, glob

VAR = "https://www.apkmirror.com/apk/google-inc/android-system-webview/android-system-webview-91-0-4472-164-release/android-system-webview-91-0-4472-164-7-android-apk-download/"
DL = "/tmp/dl"
os.makedirs(DL, exist_ok=True)

def log(*a):
    print(*a, flush=True)

def wait_files(t=120):
    for _ in range(t):
        f = [x for x in os.listdir(DL) if not x.endswith(".crdownload")]
        if f:
            return f
        time.sleep(2)
    return []

opts = uc.ChromeOptions()
opts.add_argument("--no-sandbox")
opts.add_argument("--disable-dev-shm-usage")
opts.add_experimental_option("prefs", {
    "download.default_directory": DL,
    "download.prompt_for_download": False,
    "download.directory_upgrade": True,
    "safebrowsing.enabled": False,
})

driver = uc.Chrome(options=opts, use_subprocess=True)
driver.execute_cdp_cmd("Page.setDownloadBehavior", {"behavior": "allow", "downloadPath": DL})

driver.get(VAR)
time.sleep(10)
log("TITLE", driver.title[:120])

btn = driver.find_element("css selector", "a.downloadButton")
href = btn.get_attribute("href") or ""
log("BTN_HREF", href[:200])
driver.execute_script("arguments[0].click()", btn)
time.sleep(12)
log("URL1", driver.current_url[:200])

# download page: find second button
hrefs = set()
for sel in ["a#downloadButton", "#downloadButton", "a[href*='download.php']", "a[href*='forcebaseapk']"]:
    try:
        for e in driver.find_elements("css selector", sel):
            h = e.get_attribute("href")
            if h:
                hrefs.add(h)
    except Exception as e:
        pass
log("HREFS", [h[:200] for h in hrefs])

m = re.search(r'href="([^"]*download\.php[^"]*)"', driver.page_source)
if m:
    log("PHP_LINK", m.group(1)[:300])

if not hrefs and m:
    hrefs.add(m.group(1))

for h in list(hrefs):
    u = h if h.startswith("http") else "https://www.apkmirror.com" + h
    log("NAV", u[:200])
    try:
        driver.get(u)
        time.sleep(6)
        f = wait_files(120)
        log("FILES_AFTER", f, [os.path.getsize(os.path.join(DL, x)) for x in f])
        if f:
            break
    except Exception as e:
        log("NAV_ERR", repr(e)[:150])

files = os.listdir(DL)
log("FINAL_FILES", [(f, os.path.getsize(os.path.join(DL, f))) for f in files])
big = [f for f in files if os.path.getsize(os.path.join(DL, f)) > 50_000_000]
if big:
    shutil.copy(os.path.join(DL, big[0]), "bundle.apks")
    log("COPIED", os.path.getsize("bundle.apks"))
else:
    log("NO_BIG_FILE")
driver.quit()
