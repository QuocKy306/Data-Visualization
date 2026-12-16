"""GĐ4 – chụp màn hình dashboard (Playwright + Chrome/Chromium có sẵn trên máy).

Chạy:  python -m src.screenshots   (tự khởi động streamlit ở cổng 8599, chụp 3 trang + trạm 4946812)
Biến môi trường CHROME_PATH để chỉ trình duyệt nếu không tìm thấy tự động.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

from src.config import FIGURES, ROOT

PORT = 8599
SHOTS = [("gd4_trang1_us1.png", "1 · Quản lý môi trường (US1)", None),
         ("gd4_trang2_us2_2161292.png", "2 · Y tế trường học (US2)", None),
         ("gd4_trang2_us2_4946812.png", "2 · Y tế trường học (US2)", "4946812"),
         ("gd4_trang3_ve_du_lieu.png", "3 · Về dữ liệu & phương pháp", None)]


def _chrome() -> str | None:
    for c in (os.environ.get("CHROME_PATH"), shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chromium-browser")):
        if c:
            return c
    return None


def wait_ready(page, timeout=90):
    page.wait_for_selector("[data-testid='stApp']", timeout=timeout * 1000)
    t0 = time.time()
    while time.time() - t0 < timeout:
        running = page.locator("[data-testid='stStatusWidget']").count()
        if not running and page.locator(".js-plotly-plot").count() > 0:
            break
        time.sleep(0.5)
    time.sleep(2.5)


def main() -> list[str]:
    FIGURES.mkdir(exist_ok=True)
    proc = subprocess.Popen([sys.executable, "-m", "streamlit", "run", str(ROOT / "app.py"), "--server.headless", "true",
                             "--server.port", str(PORT), "--browser.gatherUsageStats", "false", "--theme.base", "light"],
                            cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    out = []
    try:
        time.sleep(6)
        with sync_playwright() as p:
            kw = {"executable_path": _chrome()} if _chrome() else {}
            b = p.chromium.launch(headless=True, args=["--no-sandbox"], **kw)
            for fname, page_name, station in SHOTS:
                pg = b.new_page(viewport={"width": 1500, "height": 4200}, device_scale_factor=1)
                pg.goto(f"http://localhost:{PORT}", wait_until="networkidle")
                wait_ready(pg)
                pg.get_by_text(page_name, exact=True).click()
                wait_ready(pg)
                if station:
                    pg.locator("[data-testid='stSelectbox']").first.click()
                    pg.keyboard.type(station)
                    pg.keyboard.press("Enter")
                    wait_ready(pg)
                bb = pg.locator("[data-testid='stMainBlockContainer']").bounding_box()
                h = int(bb["y"] + bb["height"] + 10) if bb else 4200
                pg.screenshot(path=str(FIGURES / fname), clip={"x": 0, "y": 0, "width": 1500, "height": min(h, 4200)})
                out.append(fname)
                pg.close()
            b.close()
    finally:
        proc.terminate()
        proc.wait(timeout=20)
    print("đã chụp:", out)
    return out


if __name__ == "__main__":
    main()
