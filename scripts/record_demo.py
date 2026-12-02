"""Record a silent StartWise demo walkthrough as MP4 (approx 3-3.5 minutes).

Shows a visible mouse pointer that moves and clicks each control.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import Locator, Page, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "demos"
RAW_DIR = OUT_DIR / "raw"
TARGET = OUT_DIR / "startwise-demo.mp4"
BASE = "http://127.0.0.1:8000"

CURSOR_JS = """
(() => {
  if (window.__demoCursor) return;
  const style = document.createElement("style");
  style.textContent = `
    #demo-cursor {
      position: fixed;
      left: 0;
      top: 0;
      width: 28px;
      height: 28px;
      margin: 0;
      padding: 0;
      pointer-events: none;
      z-index: 2147483647;
      transform: translate(-2px, -2px);
      transition: left 0.55s cubic-bezier(0.22, 1, 0.36, 1),
                  top 0.55s cubic-bezier(0.22, 1, 0.36, 1);
      filter: drop-shadow(0 1px 2px rgba(0,0,0,0.45));
    }
    #demo-cursor svg { display: block; width: 28px; height: 28px; }
    #demo-cursor.clicking {
      transition-duration: 0.08s;
      transform: translate(-2px, -2px) scale(0.88);
    }
    #demo-click-ripple {
      position: fixed;
      width: 18px;
      height: 18px;
      margin-left: -9px;
      margin-top: -9px;
      border-radius: 50%;
      border: 2px solid rgba(20, 90, 160, 0.95);
      background: rgba(40, 140, 220, 0.28);
      pointer-events: none;
      z-index: 2147483646;
      opacity: 0;
      transform: scale(0.4);
    }
    #demo-click-ripple.show {
      animation: demo-ripple 0.45s ease-out forwards;
    }
    @keyframes demo-ripple {
      0% { opacity: 0.95; transform: scale(0.4); }
      100% { opacity: 0; transform: scale(2.4); }
    }
  `;
  document.documentElement.appendChild(style);

  const cursor = document.createElement("div");
  cursor.id = "demo-cursor";
  cursor.innerHTML = `
    <svg viewBox="0 0 28 28" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <path d="M5 3.5 L5 22.5 L11.2 16.8 L15.8 25.2 L18.7 23.7 L14.1 15.2 L21.5 15.2 Z"
            fill="#ffffff" stroke="#111111" stroke-width="1.4" stroke-linejoin="round"/>
    </svg>
  `;
  document.documentElement.appendChild(cursor);

  const ripple = document.createElement("div");
  ripple.id = "demo-click-ripple";
  document.documentElement.appendChild(ripple);

  window.__demoCursor = {
    x: 80,
    y: 120,
    move(x, y) {
      this.x = x;
      this.y = y;
      cursor.style.left = `${x}px`;
      cursor.style.top = `${y}px`;
    },
    async clickPulse() {
      cursor.classList.add("clicking");
      ripple.style.left = `${this.x}px`;
      ripple.style.top = `${this.y}px`;
      ripple.classList.remove("show");
      void ripple.offsetWidth;
      ripple.classList.add("show");
      await new Promise(r => setTimeout(r, 120));
      cursor.classList.remove("clicking");
    }
  };
  window.__demoCursor.move(80, 120);
})();
"""


def find_ffmpeg() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    patterns = [
        Path.home() / "AppData/Local/Microsoft/WinGet/Packages",
        Path("C:/ffmpeg"),
        Path("C:/Program Files"),
    ]
    for base in patterns:
        if not base.exists():
            continue
        for path in base.rglob("ffmpeg.exe"):
            return str(path)
    raise SystemExit("ffmpeg not found. Install Gyan.FFmpeg or add ffmpeg to PATH.")


def install_cursor(page: Page) -> None:
    page.add_init_script(CURSOR_JS)
    page.evaluate(CURSOR_JS)


def center_of(locator: Locator) -> tuple[float, float]:
    box = locator.bounding_box()
    if not box:
        raise RuntimeError("Target has no bounding box")
    return box["x"] + box["width"] / 2, box["y"] + box["height"] / 2


def move_cursor(page: Page, x: float, y: float, travel_ms: int = 650) -> None:
    page.evaluate(
        """([x, y]) => {
          if (!window.__demoCursor) throw new Error('cursor missing');
          window.__demoCursor.move(x, y);
        }""",
        [x, y],
    )
    page.mouse.move(x, y)
    page.wait_for_timeout(travel_ms)


def pointer_click(page: Page, locator: Locator, pause: float = 2.2, travel_ms: int = 650) -> None:
    locator.scroll_into_view_if_needed()
    page.wait_for_timeout(180)
    x, y = center_of(locator)
    move_cursor(page, x, y, travel_ms=travel_ms)
    page.evaluate("""async () => {
      if (!window.__demoCursor) throw new Error('cursor missing');
      await window.__demoCursor.clickPulse();
    }""")
    locator.click(force=True)
    page.wait_for_timeout(int(pause * 1000))


def click_answer(page: Page, label: str, pause: float = 2.4) -> None:
    locator = page.get_by_role("button", name=label, exact=True).first
    pointer_click(page, locator, pause=pause)


def open_details(page: Page, summary: str, pause: float = 3.0) -> None:
    locator = page.locator("summary", has_text=summary).first
    pointer_click(page, locator, pause=pause, travel_ms=700)


def pick_model(page: Page, query: str, label: str, pause: float = 2.6) -> None:
    search = page.locator("#pick-search")
    pointer_click(page, search, pause=0.6, travel_ms=600)
    search.fill("")
    for char in query:
        search.type(char, delay=70)
    page.wait_for_timeout(700)
    option = page.get_by_role("option", name=label).first
    pointer_click(page, option, pause=pause, travel_ms=700)


def unknown_bike_path(page: Page) -> None:
    page.wait_for_timeout(2800)
    move_cursor(page, 420, 360, travel_ms=800)
    page.wait_for_timeout(700)

    click_answer(page, "I don’t know", 2.5)
    click_answer(page, "I don’t know", 2.3)
    click_answer(page, "I can’t check", 2.3)
    click_answer(page, "No", 2.1)
    click_answer(page, "Electric start button", 2.3)
    click_answer(page, "It clicked without turning the engine", 2.5)
    click_answer(page, "Several quick clicks", 2.3)
    click_answer(page, "I didn’t notice", 2.3)
    click_answer(page, "Yes", 2.3)
    click_answer(page, "I don?t know / cannot check", 2.1)
    click_answer(page, "I don?t know / cannot check", 2.1)
    click_answer(page, "I don?t know / cannot check", 2.1)
    click_answer(page, "I don?t know", 2.6)

    page.wait_for_selector(".assessment-board", timeout=10000)
    page.wait_for_timeout(3200)
    pointer_click(page, page.locator(".rank-tab").nth(0), pause=2.2)
    open_details(page, "Why this assumption?", 3.4)
    open_details(page, "How to verify", 3.0)
    pointer_click(page, page.locator(".rank-tab").nth(1), pause=2.4)
    pointer_click(page, page.locator(".rank-tab").nth(2), pause=2.4)
    pointer_click(page, page.locator(".rank-tab").nth(0), pause=1.8)
    open_details(page, "Incomplete information", 3.5)
    open_details(page, "How the engine reasoned", 4.2)
    page.mouse.wheel(0, 420)
    page.wait_for_timeout(2800)


def fz_v2_path(page: Page) -> None:
    pointer_click(page, page.get_by_role("button", name="Start over").first, pause=2.8, travel_ms=800)
    click_answer(page, "Yamaha", 2.3)
    pick_model(page, "FZ V2", "Yamaha FZ V2", 2.5)
    click_answer(page, "2017", 2.2)
    click_answer(page, "Yes, it matches", 2.3)
    open_details(page, "Catalogue", 2.8)
    click_answer(page, "No", 2.1)
    click_answer(page, "Electric start button", 2.2)
    click_answer(page, "The engine turned but did not start", 2.5)
    click_answer(page, "Fuel was indicated", 2.3)
    click_answer(page, "Yes", 2.3)
    click_answer(page, "I don?t know / cannot check", 2.1)
    click_answer(page, "I don?t know", 2.6)

    page.wait_for_selector(".assessment-board", timeout=10000)
    page.wait_for_timeout(3200)
    open_details(page, "Why this assumption?", 3.4)
    open_details(page, "How to verify", 3.0)
    if page.locator(".rank-tab").count() > 1:
        pointer_click(page, page.locator(".rank-tab").nth(1), pause=2.3)
        pointer_click(page, page.locator(".rank-tab").nth(0), pause=1.9)
    open_details(page, "How the engine reasoned", 3.8)
    page.mouse.wheel(0, 380)
    page.wait_for_timeout(3200)


def convert_webm_to_mp4(ffmpeg: str, webm: Path, mp4: Path) -> None:
    cmd = [
        ffmpeg, "-y", "-i", str(webm),
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", "-an", str(mp4),
    ]
    subprocess.run(cmd, check=True)


def probe_duration(ffmpeg: str, path: Path) -> float:
    ffprobe = str(Path(ffmpeg).with_name("ffprobe.exe"))
    if not Path(ffprobe).exists():
        ffprobe = shutil.which("ffprobe") or ffprobe
    result = subprocess.run(
        [
            ffprobe, "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(result.stdout.strip())


def ensure_duration(
    ffmpeg: str,
    source: Path,
    target: Path,
    target_s: float = 200,
    min_s: float = 180,
    max_s: float = 210,
) -> None:
    duration = probe_duration(ffmpeg, source)
    print(f"Raw duration: {duration:.1f}s")
    if min_s <= duration <= max_s:
        if source.resolve() != target.resolve():
            shutil.copy2(source, target)
        return
    if duration < min_s:
        factor = target_s / max(duration, 0.1)
        print(f"Stretching by {factor:.3f}x to reach ~{target_s:.0f}s")
        filter_arg = f"setpts={factor}*PTS"
    else:
        factor = duration / max_s
        print(f"Speeding by {factor:.3f}x to fit ~{max_s:.0f}s")
        filter_arg = f"setpts=PTS/{factor}"
    cmd = [
        ffmpeg, "-y", "-i", str(source),
        "-vf", filter_arg,
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", "-an", str(target),
    ]
    subprocess.run(cmd, check=True)
    print(f"Final duration: {probe_duration(ffmpeg, target):.1f}s")


def record(channel: str | None) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if RAW_DIR.exists():
        shutil.rmtree(RAW_DIR)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as playwright:
        launch_kwargs = {
            "headless": True,
            "args": ["--window-size=1440,900"],
        }
        if channel:
            launch_kwargs["channel"] = channel
        browser = playwright.chromium.launch(**launch_kwargs)
        context = browser.new_context(
            viewport={"width": 1440, "height": 900},
            record_video_dir=str(RAW_DIR),
            record_video_size={"width": 1440, "height": 900},
        )
        page = context.new_page()
        install_cursor(page)
        page.goto(BASE, wait_until="networkidle")
        page.wait_for_selector("#panel button, #panel .options", timeout=15000)
        install_cursor(page)
        unknown_bike_path(page)
        fz_v2_path(page)
        page.wait_for_timeout(2200)
        video_path = Path(page.video.path())
        context.close()
        browser.close()
        return video_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--channel", default="msedge", help="chrome, msedge, or empty for bundled chromium")
    args = parser.parse_args()
    ffmpeg = find_ffmpeg()
    channel = args.channel.strip() or None
    print(f"Recording with visible cursor, channel={channel or 'bundled chromium'}", flush=True)
    webm = record(channel)
    print(f"Raw video: {webm}", flush=True)
    interim = OUT_DIR / "startwise-demo-raw.mp4"
    convert_webm_to_mp4(ffmpeg, webm, interim)
    ensure_duration(ffmpeg, interim, TARGET)
    print(f"Saved: {TARGET}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
