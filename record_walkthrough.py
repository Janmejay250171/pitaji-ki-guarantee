import io
import math
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
from scipy.io import wavfile

# ==============================================================================
# CONFIGURATION
# ==============================================================================
APP_URL = "http://localhost:5173/"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

ROOT_DIR = Path(__file__).resolve().parent
OUTPUT_MP4 = ROOT_DIR / "pitaji-ki-guarantee-walkthrough.mp4"
TEMP_VIDEO_MP4 = ROOT_DIR / "_temp_video.mp4"
TEMP_AUDIO_WAV = ROOT_DIR / "_temp_audio.wav"

WIDTH = 1920
HEIGHT = 1080
TOP_H = 885
BOT_H = 195  # 885 + 195 = 1080
FPS = 30
DURATION = 75.0
TOTAL_FRAMES = int(FPS * DURATION)  # 2250 frames

VIEWPORT_W = 2040
VIEWPORT_H = 940  # 2040 / 940 ≈ 1920 / 885; fits Header + Controls + Full Screen A + Phone at scrollY=0
DEVICE_SCALE = 1.25  # 2550 x 1175 downsampled cleanly to 1920 x 885

# Brand Colors
NAVY = (20, 40, 80)           # #142850
NAVY_DARK = (13, 27, 56)      # #0D1B38
NAVY_CARD = (29, 55, 106)     # #1D376A
EMERALD = (27, 122, 86)       # #1B7A56
EMERALD_BRIGHT = (52, 211, 153)
CRIMSON = (220, 38, 38)       # #DC2626
BLUE_ACCENT = (37, 99, 235)   # #2563EB
WHITE = (255, 255, 255)
SLATE_LIGHT = (148, 163, 184) # #94A3B8
SLATE_SOFT = (203, 213, 225)  # #CBD5E1
BORDER_MUTED = (51, 75, 122)

# Exact 6-Scene Keyframe Definitions
SCENES = [
    {
        "num": "01",
        "start": 0.0,
        "end": 13.0,
        "timer": "00:00–00:13",
        "tag": "THE PROBLEM: MORATORIUM RISK",
        "tag_color": CRIMSON,
        "cue": "SCENE 1 • THE HOOK & MORATORIUM PROBLEM — AARAV SHARMA (₹12L LOAN • UNPROTECTED)",
        "script": (
            "Gen Z students don't buy term insurance out of fear of dying—they fear burdening their parents. "
            "During the 4-year college moratorium, 0% principal is repaid, leaving Pitaji's ₹15 Lakh "
            "retirement FD 100% exposed."
        ),
    },
    {
        "num": "02",
        "start": 13.0,
        "end": 26.0,
        "timer": "00:13–00:26",
        "tag": "STAGE 1: GROUP CREDIT SHIELD",
        "tag_color": EMERALD,
        "cue": "SCENE 2 • SHIELDING PITAJI AT LOAN SANCTION — DIGILOCKER & WHATSAPP CERTIFICATE",
        "script": (
            "With Pitaji Ki Guarantee, a group credit-life shield attaches automatically at SBI loan sanction "
            "for just ₹95 a month—protecting Pitaji's FD 100% and sending an instant DigiLocker shield to his WhatsApp."
        ),
    },
    {
        "num": "03",
        "start": 26.0,
        "end": 37.0,
        "timer": "00:26–00:37",
        "tag": "RBI TIERS & PERSONA SYNC",
        "tag_color": BLUE_ACCENT,
        "cue": "SCENE 3 • PERSONA FLEXIBILITY — PRIYA (₹22L HOME) → ROHAN (₹6.5L MUMMY'S FD) → AARAV",
        "script": (
            "Whether it's a ₹22 Lakh MBA home-paper collateral or a ₹6.5 Lakh co-signed B.Sc loan, "
            "the shield dynamically adapts to every Indian family and RBI collateral tier."
        ),
    },
    {
        "num": "04",
        "start": 37.0,
        "end": 52.0,
        "timer": "00:37–00:52",
        "tag": "STAGE 2: SALARY-DAY TRIGGER",
        "tag_color": EMERALD,
        "cue": "SCENE 4 • FIRST SALARY DAY (AGE 22) — ₹65,000 SBI CREDIT UNLOCKS ZERO-MEDICAL TERM",
        "script": (
            "The magic happens on First Salary Day at age 22. The moment ₹65,000 hits Aarav's SBI account, "
            "his reducing loan cover converts in one tap into a personal 30-year level-term policy—with zero fresh medical tests."
        ),
    },
    {
        "num": "05",
        "start": 52.0,
        "end": 64.0,
        "timer": "00:52–01:04",
        "tag": "AGE-22 LOCK & ACTIVATION",
        "tag_color": EMERALD,
        "cue": "SCENE 5 • TENURE CHOICE (AGE 52 / 60), 2X COVER TOP-UP & 1-TAP LIFELONG ACTIVATION",
        "script": (
            "Graduates lock in dirt-cheap age-22 rates till age 52 or 60, scale cover up to 2x with zero "
            "underwriting friction, and activate lifelong protection in one tap."
        ),
    },
    {
        "num": "06",
        "start": 64.0,
        "end": 75.0,
        "timer": "01:04–01:15",
        "tag": "BOARDROOM UNIT ECONOMICS",
        "tag_color": NAVY_CARD,
        "cue": "SCENE 6 • SBI LIFE ECOSYSTEM MOAT — ~₹0 CAC, 88%+ PERSISTENCY & 30-YEAR RETAIL LTV",
        "script": (
            "For SBI Life, this delivers near-zero CAC inside SBI's 40,000+ branch loan funnel, "
            "88%+ salary auto-debit persistency, and high 30-year retail LTV. Pitaji ka bojh, ab SBI Life ka bharosa."
        ),
    },
]

KEYFRAME_TIMESTAMPS = [
    (6.0, "keyframe_0006.png"),
    (20.0, "keyframe_0020.png"),
    (45.0, "keyframe_0045.png"),
    (70.0, "keyframe_0110.png"),
]

# Cursor overlay injected into Playwright so CSS :hover + sharp SVG cursor work together
CURSOR_INIT_SCRIPT = """
(() => {
  window.addEventListener('DOMContentLoaded', () => {
    const style = document.createElement('style');
    style.textContent = `
      html, body { scrollbar-width: none !important; -ms-overflow-style: none !important; }
      html::-webkit-scrollbar, body::-webkit-scrollbar { display: none !important; }
      #pkg-cursor {
        position: fixed;
        top: 0;
        left: 0;
        width: 28px;
        height: 28px;
        pointer-events: none;
        z-index: 2147483647;
        transform: translate3d(-100px, -100px, 0);
        filter: drop-shadow(0 3px 6px rgba(15, 23, 42, 0.35));
      }
      .pkg-ripple {
        position: fixed;
        width: 14px;
        height: 14px;
        border-radius: 9999px;
        border: 3px solid #1B7A56;
        background: rgba(27, 122, 86, 0.18);
        pointer-events: none;
        z-index: 2147483646;
        transform: translate(-50%, -50%) scale(0.6);
        opacity: 1;
        transition: transform 420ms cubic-bezier(0.16, 1, 0.3, 1), opacity 420ms ease-out;
      }
    `;
    document.head.appendChild(style);

    const cursor = document.createElement('div');
    cursor.id = 'pkg-cursor';
    cursor.innerHTML = `
      <svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M5 3L22 14.5L13.5 16.5L10 24L5 3Z" fill="#142850" stroke="#FFFFFF" stroke-width="2" stroke-linejoin="round"/>
      </svg>
    `;
    document.body.appendChild(cursor);

    window.addEventListener('mousemove', (e) => {
      cursor.style.transform = `translate3d(${e.clientX - 4}px, ${e.clientY - 2}px, 0)`;
    }, { passive: true });

    window.addEventListener('mousedown', (e) => {
      const ripple = document.createElement('div');
      ripple.className = 'pkg-ripple';
      ripple.style.left = `${e.clientX}px`;
      ripple.style.top = `${e.clientY}px`;
      document.body.appendChild(ripple);
      requestAnimationFrame(() => {
        ripple.style.transform = 'translate(-50%, -50%) scale(2.8)';
        ripple.style.opacity = '0';
      });
      setTimeout(() => ripple.remove(), 460);
    }, { passive: true });
  });
})();
"""


def ease_in_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 3 * u * u - 2 * u * u * u


class BrowserChoreographer:
    def __init__(self, page, cdp):
        self.page = page
        self.cdp = cdp
        self.t0 = time.perf_counter()
        self.cursor_x = 720.0
        self.cursor_y = 200.0
        self.frames = []  # List of (t_elapsed, jpeg_bytes)
        self.sound_events = []  # List of (t_elapsed, sound_type)

    def now(self) -> float:
        return time.perf_counter() - self.t0

    def capture_frame(self):
        t = self.now()
        res = self.cdp.send(
            "Page.captureScreenshot",
            {"format": "jpeg", "quality": 93},
        )
        import base64
        self.frames.append((t, base64.b64decode(res["data"])))

    def wait_until(self, target_t: float):
        while self.now() < target_t:
            loop_start = time.perf_counter()
            self.capture_frame()
            dt = time.perf_counter() - loop_start
            sleep_for = max(0.0, (1.0 / 32.0) - dt)
            if sleep_for > 0 and self.now() + sleep_for < target_t:
                time.sleep(sleep_for)

    def smooth_scroll(self, target_y: float, duration: float = 1.0):
        start_y = float(self.page.evaluate("window.scrollY"))
        t_start = self.now()
        while True:
            elapsed = self.now() - t_start
            u = min(1.0, elapsed / max(0.05, duration))
            curr_y = start_y + (target_y - start_y) * ease_in_out(u)
            self.page.evaluate(f"window.scrollTo(0, {curr_y:.2f})")
            self.capture_frame()
            if u >= 1.0:
                break
            time.sleep(0.012)

    def ensure_visible_y(self, locator, margin_top=70, margin_bottom=90, duration=0.75):
        box = locator.bounding_box()
        if not box:
            return
        curr_scroll = float(self.page.evaluate("window.scrollY"))
        elem_top = box["y"]
        elem_bot = box["y"] + box["height"]
        if elem_top < margin_top:
            target = max(0.0, curr_scroll + elem_top - margin_top)
            self.smooth_scroll(target, duration=duration)
        elif elem_bot > VIEWPORT_H - margin_bottom:
            target = max(0.0, curr_scroll + (elem_bot - (VIEWPORT_H - margin_bottom)))
            self.smooth_scroll(target, duration=duration)

    def smooth_move_to(self, x: float, y: float, duration: float = 0.7):
        start_x, start_y = self.cursor_x, self.cursor_y
        t_start = self.now()
        while True:
            elapsed = self.now() - t_start
            u = min(1.0, elapsed / max(0.05, duration))
            e = ease_in_out(u)
            cx = start_x + (x - start_x) * e
            cy = start_y + (y - start_y) * e
            self.page.mouse.move(cx, cy)
            self.cursor_x, self.cursor_y = cx, cy
            self.capture_frame()
            if u >= 1.0:
                break
            time.sleep(0.012)

    def move_to_locator(self, locator, duration: float = 0.75, ensure_visible=True):
        if ensure_visible:
            self.ensure_visible_y(locator, duration=0.65)
        box = locator.bounding_box()
        if not box:
            raise RuntimeError("Target locator has no bounding box")
        tx = box["x"] + box["width"] * 0.5
        ty = box["y"] + box["height"] * 0.5
        self.smooth_move_to(tx, ty, duration=duration)
        return tx, ty

    def click_locator(self, locator, sound_type="click", move_duration=0.7):
        tx, ty = self.move_to_locator(locator, duration=move_duration)
        self.page.mouse.down()
        self.sound_events.append((self.now(), sound_type))
        self.capture_frame()
        time.sleep(0.05)
        self.page.mouse.up()
        self.capture_frame()

    def smooth_drag_slider(self, selector: str, duration: float = 3.0, steps: int = 20):
        loc = self.page.locator(selector)
        self.ensure_visible_y(loc, margin_top=90, margin_bottom=110, duration=0.45)
        box = loc.bounding_box()
        if not box:
            return
        start_x = box["x"] + 8
        end_x = box["x"] + box["width"] - 6
        mid_y = box["y"] + box["height"] * 0.5
        self.smooth_move_to(start_x, mid_y, duration=0.4)
        self.page.mouse.down()
        self.sound_events.append((self.now(), "click"))
        step_dur = max(0.05, duration / steps)
        for s in range(1, steps + 1):
            u = s / steps
            e = ease_in_out(u)
            cx = start_x + (end_x - start_x) * e
            self.page.mouse.move(cx, mid_y)
            self.cursor_x, self.cursor_y = cx, mid_y
            self.capture_frame()
            time.sleep(step_dur * 0.65)
        self.page.mouse.up()
        self.capture_frame()


def run_browser_choreography():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_EXE,
            headless=True,
            args=["--disable-gpu-vsync"],
        )
        context = browser.new_context(
            viewport={"width": VIEWPORT_W, "height": VIEWPORT_H},
            device_scale_factor=DEVICE_SCALE,
        )
        page = context.new_page()
        page.add_init_script(CURSOR_INIT_SCRIPT)
        cdp = context.new_cdp_session(page)

        page.goto(APP_URL, wait_until="networkidle")
        page.wait_for_timeout(500)

        # Ensure exact default state via Reset Demo
        reset_btn = page.locator('button:has-text("Reset Demo")')
        if reset_btn.count() > 0:
            reset_btn.click()
            page.wait_for_timeout(300)

        choreo = BrowserChoreographer(page, cdp)
        # Position cursor calmly over the Red Risk card center at start
        risk_heading = page.locator('h3:has-text("AT RISK: Parent Liable for Unpaid Loan")')
        risk_box = risk_heading.bounding_box()
        init_x = (risk_box["x"] + risk_box["width"] * 0.5) if risk_box else 460
        init_y = (risk_box["y"] + risk_box["height"] * 0.5) if risk_box else 440
        choreo.page.mouse.move(init_x, init_y)
        choreo.cursor_x, choreo.cursor_y = init_x, init_y
        choreo.capture_frame()

        # ======================================================================
        # SCENE 1 (00:00 – 00:13): Hook & Moratorium Problem
        # ======================================================================
        choreo.wait_until(4.0)
        choreo.move_to_locator(risk_heading, duration=0.9, ensure_visible=False)
        choreo.wait_until(7.5)
        fd_callout = page.locator("text=Father's Retirement FD").first
        choreo.move_to_locator(fd_callout, duration=1.0, ensure_visible=False)
        choreo.wait_until(13.0)

        # ======================================================================
        # SCENE 2 (00:13 – 00:26): Stage 1 Shielding Pitaji & WhatsApp Copy
        # ======================================================================
        choreo.wait_until(13.6)
        shield_toggle = page.locator('button:has-text("Shielded")').first
        choreo.click_locator(shield_toggle, sound_type="shield_chime", move_duration=0.8)
        choreo.wait_until(16.0)

        choreo.smooth_scroll(110, duration=0.8)
        choreo.wait_until(18.3)

        wa_btn = page.locator('button:has-text("Send WhatsApp Copy")')
        choreo.click_locator(wa_btn, sound_type="ping", move_duration=0.8)
        choreo.wait_until(26.0)

        # ======================================================================
        # SCENE 3 (00:26 – 00:37): Persona Flexibility & RBI Collateral Rules
        # ======================================================================
        choreo.smooth_scroll(0, duration=0.65)
        choreo.wait_until(26.9)
        priya_chip = page.locator('button:has-text("Priya Nair")').first
        choreo.click_locator(priya_chip, sound_type="click", move_duration=0.6)
        choreo.wait_until(29.9)

        rohan_chip = page.locator('button:has-text("Rohan Verma")').first
        choreo.click_locator(rohan_chip, sound_type="click", move_duration=0.6)
        choreo.wait_until(31.3)

        choreo.click_locator(wa_btn, sound_type="ping", move_duration=0.7)
        # Wait for toast (~3.2s) to fade cleanly before switching back to Aarav
        choreo.wait_until(35.4)

        choreo.smooth_scroll(0, duration=0.3)
        aarav_chip = page.locator('button:has-text("Aarav Sharma")').first
        choreo.click_locator(aarav_chip, sound_type="click", move_duration=0.55)
        choreo.wait_until(37.0)

        # ======================================================================
        # SCENE 4 (00:37 – 00:52): Stage 2 First Salary Day & Zero-Medical
        # ======================================================================
        stage2_heading = page.locator('h2:has-text("First-Salary Zero-Medical Conversion Engine")')
        box_s2 = stage2_heading.bounding_box()
        if box_s2:
            target_scroll = float(page.evaluate("window.scrollY")) + box_s2["y"] - 24
            choreo.smooth_scroll(target_scroll, duration=1.4)

        choreo.wait_until(39.1)
        salary_btn = page.locator('button:has-text("Simulate First Salary Credit")')
        choreo.click_locator(salary_btn, sound_type="ping", move_duration=0.8)
        choreo.wait_until(42.2)

        sms_alert = page.locator('text=SBI SMS ALERT • A/C XX4821').first
        choreo.move_to_locator(sms_alert, duration=0.8, ensure_visible=False)
        choreo.wait_until(44.8)

        check1 = page.locator('text=Zero Medical Checkups').first
        choreo.move_to_locator(check1, duration=0.8, ensure_visible=False)
        choreo.wait_until(47.8)

        compare_strip = page.locator('text=Why Convert vs. Buying Fresh at Age 22').first
        choreo.move_to_locator(compare_strip, duration=0.9, ensure_visible=True)
        choreo.wait_until(52.0)

        # ======================================================================
        # SCENE 5 (00:52 – 01:04): Tenure Choice, 2x Top-Up & Plan Activation
        # ======================================================================
        age60_btn = page.locator('button:has-text("38 Yrs (Till Age 60")')
        choreo.click_locator(age60_btn, sound_type="click", move_duration=0.75)
        choreo.wait_until(54.8)

        age52_btn = page.locator('button:has-text("30 Yrs (Till Age 52")')
        choreo.click_locator(age52_btn, sound_type="click", move_duration=0.6)
        choreo.wait_until(56.5)

        choreo.smooth_drag_slider('#topup-slider', duration=3.0, steps=20)
        choreo.wait_until(60.1)

        activate_btn = page.locator('button:has-text("Activate Lifelong Term Plan")')
        choreo.click_locator(activate_btn, sound_type="celebrate", move_duration=0.75)
        choreo.wait_until(64.0)

        # ======================================================================
        # SCENE 6 (01:04 – 01:15): Unit Economics & SBI Ecosystem Moat
        # ======================================================================
        max_scroll = float(page.evaluate("document.documentElement.scrollHeight - window.innerHeight"))
        choreo.smooth_scroll(max_scroll, duration=1.6)
        choreo.wait_until(66.8)

        ltv_card = page.locator('text=30-Year Retail LTV').first
        choreo.move_to_locator(ltv_card, duration=1.2, ensure_visible=False)
        choreo.wait_until(75.2)

        browser.close()
        return choreo.frames, choreo.sound_events


def synthesize_audio(sound_events):
    sr = 44100
    n_samples = int(sr * DURATION)
    audio = np.zeros((n_samples, 2), dtype=np.float64)

    def add_tone(t_sec, freqs, dur, amp=0.10, decay=8.0, wave="sine"):
        start_idx = int(t_sec * sr)
        length = int(dur * sr)
        if start_idx >= n_samples:
            return
        end_idx = min(n_samples, start_idx + length)
        actual_len = end_idx - start_idx
        t = np.linspace(0, actual_len / sr, actual_len, endpoint=False)
        env = np.exp(-decay * t) * (1.0 - np.exp(-120.0 * t))
        sig = np.zeros(actual_len, dtype=np.float64)
        for f in freqs:
            if wave == "sine":
                sig += np.sin(2 * np.pi * f * t)
            else:
                sig += 0.7 * np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
        sig = (sig / max(1, len(freqs))) * env * amp
        audio[start_idx:end_idx, 0] += sig
        audio[start_idx:end_idx, 1] += sig

    for t_ev, kind in sound_events:
        if t_ev >= DURATION - 0.5:
            continue
        if kind == "click":
            add_tone(t_ev, [950.0, 1420.0], 0.045, amp=0.075, decay=55.0)
        elif kind == "shield_chime":
            add_tone(t_ev, [523.25, 659.25], 0.45, amp=0.095, decay=6.0, wave="warm")
            add_tone(t_ev + 0.09, [783.99, 1046.50], 0.55, amp=0.09, decay=5.5, wave="warm")
        elif kind == "ping":
            add_tone(t_ev, [880.0], 0.14, amp=0.085, decay=16.0)
            add_tone(t_ev + 0.08, [1318.51], 0.35, amp=0.09, decay=8.5)
        elif kind == "celebrate":
            # Warm C major 9 arpeggiated resolve
            for offset, freq in [(0.0, 523.25), (0.07, 659.25), (0.14, 783.99), (0.21, 987.77), (0.28, 1174.66)]:
                add_tone(t_ev + offset, [freq], 0.85, amp=0.085, decay=4.2, wave="warm")

    # Normalize safely to ~ -18 dBFS peak (0.125 amplitude)
    peak = np.max(np.abs(audio))
    if peak > 0:
        audio = audio * (0.125 / peak)

    pcm16 = np.int16(np.clip(audio, -1.0, 1.0) * 32767)
    wavfile.write(str(TEMP_AUDIO_WAV), sr, pcm16)


def load_font(size, bold=False):
    candidates = (
        [
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\calibrib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\calibri.ttf",
            r"C:\Windows\Fonts\arial.ttf",
        ]
    )
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    curr = ""
    for w in words:
        test = f"{curr} {w}".strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_width:
            curr = test
        else:
            if curr:
                lines.append(curr)
            curr = w
    if curr:
        lines.append(curr)
    return lines


def build_scene_lower_third_base(scene):
    bar = Image.new("RGB", (WIDTH, BOT_H), NAVY)
    draw = ImageDraw.Draw(bar)

    font_badge = load_font(15, bold=True)
    font_tag = load_font(14, bold=True)
    font_cue = load_font(14, bold=True)
    font_script = load_font(26, bold=True)
    font_right = load_font(13, bold=True)

    # Progress track at top of lower-third (6px high)
    draw.rectangle([0, 0, WIDTH, 6], fill=NAVY_DARK)

    # Left Pill (x=28, w=220, y=22, h=152)
    draw.rounded_rectangle([28, 22, 248, 174], radius=14, fill=NAVY_CARD, outline=BORDER_MUTED, width=1)
    draw.text((44, 36), f"SCENE {scene['num']} / 06", font=font_badge, fill=EMERALD_BRIGHT)
    draw.text((44, 60), scene["timer"], font=font_badge, fill=WHITE)

    # Dynamic stage tag pill inside left card
    draw.rounded_rectangle([40, 96, 236, 158], radius=10, fill=scene["tag_color"])
    tag_lines = wrap_text(draw, scene["tag"], font_tag, 176)
    ty = 127 - (len(tag_lines) * 18) // 2
    for line in tag_lines:
        bbox = draw.textbbox((0, 0), line, font=font_tag)
        lw = bbox[2] - bbox[0]
        draw.text((138 - lw // 2, ty), line, font=font_tag, fill=WHITE)
        ty += 19

    # Center Hero Script Area (x=268 to 1652 => 1384px wide)
    draw.text((274, 24), scene["cue"], font=font_cue, fill=SLATE_LIGHT)
    script_lines = wrap_text(draw, f'"{scene["script"]}"', font_script, 1368)
    sy = 54 if len(script_lines) <= 2 else 48
    if len(script_lines) == 2:
        sy = 66
    for line in script_lines[:3]:
        draw.text((274, sy), line, font=font_script, fill=WHITE)
        sy += 36

    # Right Indicator Box (x=1672, w=220, y=22, h=152)
    draw.rounded_rectangle([1672, 22, 1892, 174], radius=14, fill=NAVY_CARD, outline=BORDER_MUTED, width=1)
    draw.text((1696, 36), "VOICEOVER CUE", font=font_right, fill=SLATE_SOFT)
    return bar


def get_scene_for_time(t: float):
    for s in SCENES:
        if s["start"] <= t < s["end"]:
            return s
    return SCENES[-1]


def composite_and_encode(frames, sound_events):
    print(f"Captured {len(frames)} browser frames. Synthesizing subtle UI audio...")
    synthesize_audio(sound_events)

    print("Pre-rendering 6 lower-third studio bars...")
    scene_bars = {s["num"]: build_scene_lower_third_base(s) for s in SCENES}
    font_timer = load_font(18, bold=True)

    cmd = [
        "ffmpeg",
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-r", str(FPS),
        "-i", "-",
        "-i", str(TEMP_AUDIO_WAV),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-movflags", "+faststart",
        str(OUTPUT_MP4),
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    frame_idx_src = 0
    num_src = len(frames)
    cached_src_idx = -1
    cached_top_img = None

    keyframe_targets = {int(round(t * FPS)): fname for t, fname in KEYFRAME_TIMESTAMPS}

    for out_idx in range(TOTAL_FRAMES):
        t_out = out_idx / FPS

        while frame_idx_src + 1 < num_src and frames[frame_idx_src + 1][0] <= t_out:
            frame_idx_src += 1

        if frame_idx_src != cached_src_idx:
            src_img = Image.open(io.BytesIO(frames[frame_idx_src][1])).convert("RGB")
            if src_img.size != (WIDTH, TOP_H):
                src_img = src_img.resize((WIDTH, TOP_H), Image.Resampling.LANCZOS)
            cached_top_img = src_img
            cached_src_idx = frame_idx_src

        scene = get_scene_for_time(t_out)
        bot_img = scene_bars[scene["num"]].copy()
        draw = ImageDraw.Draw(bot_img)

        # Progress bar (0% -> 100% across 75s)
        prog_w = max(4, int(WIDTH * min(1.0, t_out / DURATION)))
        draw.rectangle([0, 0, prog_w, 6], fill=EMERALD)
        draw.rectangle([max(0, prog_w - 10), 0, prog_w, 6], fill=EMERALD_BRIGHT)

        # Animated 9-bar audio waveform in Right Indicator
        wx_start = 1702
        base_y = 112
        for b in range(9):
            amp = 0.35 + 0.65 * abs(math.sin(t_out * 6.5 + b * 0.75))
            bh = int(10 + 28 * amp)
            x0 = wx_start + b * 18
            y0 = base_y - bh // 2
            y1 = base_y + bh // 2
            col = EMERALD_BRIGHT if b % 2 == 0 else EMERALD
            draw.rounded_rectangle([x0, y0, x0 + 9, y1], radius=4, fill=col)

        # Live elapsed clock
        mins = int(t_out) // 60
        secs = int(t_out) % 60
        draw.text((1716, 140), f"{mins:02d}:{secs:02d} / 01:15", font=font_timer, fill=WHITE)

        canvas = Image.new("RGB", (WIDTH, HEIGHT))
        canvas.paste(cached_top_img, (0, 0))
        canvas.paste(bot_img, (0, TOP_H))

        if out_idx in keyframe_targets:
            kf_path = ROOT_DIR / keyframe_targets[out_idx]
            canvas.save(str(kf_path))
            print(f"Saved verification keyframe: {kf_path.name} (t={t_out:.2f}s)")

        proc.stdin.write(canvas.tobytes())

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed with exit code {ret}")

    if TEMP_AUDIO_WAV.exists():
        TEMP_AUDIO_WAV.unlink()
    if TEMP_VIDEO_MP4.exists():
        TEMP_VIDEO_MP4.unlink()


def main():
    frames, sound_events = run_browser_choreography()
    composite_and_encode(frames, sound_events)
    print(f"SUCCESS: Encoded {OUTPUT_MP4}")


if __name__ == "__main__":
    main()
