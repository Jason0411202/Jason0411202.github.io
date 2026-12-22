"""啟動無頭瀏覽器，供截圖與動畫測試共用。

依序嘗試：環境變數 CSES_BROWSER 指定的執行檔、Playwright 自己安裝的 Chromium、系統的 Chrome、系統的 Edge。
需要 `pip install playwright`；沒有任何瀏覽器時執行 `playwright install --with-deps chromium`。
"""
import os


def launch(p):
    exe = os.environ.get('CSES_BROWSER')
    if exe:
        return p.chromium.launch(executable_path=exe, headless=True)
    errors = []
    for kw in ({}, {'channel': 'chrome'}, {'channel': 'msedge'}):
        try:
            return p.chromium.launch(headless=True, **kw)
        except Exception as e:  # noqa: BLE001
            errors.append(str(e).strip().splitlines()[0])
    raise SystemExit('找不到可用的瀏覽器：\n' + '\n'.join(errors))
