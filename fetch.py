import undetected_chromedriver as uc
import time, os, glob, shutil

VAR = "https://www.apkmirror.com/apk/google-inc/android-system-webview/android-system-webview-91-0-4472-164-release/android-system-webview-91-0-4472-164-7-android-apk-download/"
DL = "/tmp/dl"
os.makedirs(DL, exist_ok=True)

def log(*a):
    print(*a, flush=True)

opts = uc.ChromeOptions()
opts.add_argument("--no-sandbox")
opts.add_argument("--disable-dev-shm-usage")
opts.add_experimental_option("prefs", {
    "download.default_directory": DL,
    "download.prompt_for_download": False,
    "download.directory_upgrade": True,
    "safebrowsing.enabled": False,
    "profile.default_content_settings.popups": 0,
})

driver = uc.Chrome(options=opts, use_subprocess=True)
driver.get(VAR)
time.sleep(10)
log("TITLE", driver.title[:120])

btn = None
for sel in ["a.downloadButton", "a.accent_bg.downloadButton", "a[href*='download']"]:
    try:
        btn = driver.find_element("css selector", sel)
        log("FOUND_BTN", sel, (btn.get_attribute("href") or "")[:120])
        break
    except Exception as e:
        log("NO", sel)

if btn:
    try:
        btn.click()
        log("CLICKED")
    except Exception as e:
        log("CLICK_ERR", repr(e)[:120])
        driver.execute_script("arguments[0].click()", btn)
        log("JS_CLICKED")

for i in range(90):
    files = os.listdir(DL)
    if files and not any(f.endswith(".crdownload") for f in files):
        break
    time.sleep(2)

files = os.listdir(DL)
log("FILES", [(f, os.path.getsize(os.path.join(DL, f))) for f in files])
big = [f for f in files if os.path.getsize(os.path.join(DL, f)) > 50_000_000]
if big:
    shutil.copy(os.path.join(DL, big[0]), "bundle.apks")
    log("COPIED", os.path.getsize("bundle.apks"))
else:
    log("NO_BIG_FILE")
driver.quit()
