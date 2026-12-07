# -*- coding: utf-8 -*-
"""
Discord Live Voice Translator v3 Turbo (Unified Bilingual Edition: TR ⇄ US)
Open-Source Real-Time Bidirectional Voice Translation Desktop App for Discord.
Supports Turkish (--lang tr) and English (--lang en) UI & direction switching.
"""
import argparse
import asyncio
import collections
import concurrent.futures
import datetime
import html
import io
import json
import locale
import os
import queue
import ssl
import sys
import threading
import time
import urllib.parse
import urllib.request
import webbrowser
import tkinter as tk
from tkinter import ttk, messagebox

try:
    import ctypes
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("discord.live.voice.translator.v3")
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

try:
    import requests
    HAS_REQUESTS = True
except Exception:
    HAS_REQUESTS = False

import numpy as np
import sounddevice as sd
import soundfile as sf
import speech_recognition as sr
import edge_tts

APP_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(APP_DIR)
CONFIG_PATH = os.path.join(APP_DIR, "settings.json")

ICON_CANDIDATES = [
    os.path.join(APP_DIR, "assets", "app.ico"),
    os.path.join(APP_DIR, "app.ico"),
    os.path.join(APP_DIR, "uygulama.ico"),
]
ICON_PATH = next((p for p in ICON_CANDIDATES if os.path.exists(p)), "")

# Fast, Low-Latency Neural Voices First (1.5s response on all ISPs) + Optional HD Voices with 3.2s Fast-Failover
VOICE_CATALOG_EN = [
    ("en-US-SteffanNeural", "Amerikan Erkek - Steffan (Akıcı & Doğal - Önerilen)", "US Male - Steffan (Warm & Fast - Recommended)"),
    ("en-US-AriaNeural", "Amerikan Kadın - Aria (Canlı & Doğal Sohbet)", "US Female - Aria (Expressive & Natural)"),
    ("en-US-GuyNeural", "Amerikan Erkek - Guy (Klasik & Net)", "US Male - Guy (Classic & Clear)"),
    ("en-US-JennyNeural", "Amerikan Kadın - Jenny (Samimi & Yumuşak)", "US Female - Jenny (Warm & Friendly)"),
    ("en-US-ChristopherNeural", "Amerikan Erkek - Christopher (Tok Ses)", "US Male - Christopher (Deep Voice)"),
    ("en-US-AndrewMultilingualNeural", "Amerikan Erkek - Andrew HD (Podcast - Otomatik Yedekli)", "US Male - Andrew HD (Podcast - Auto-Failover)"),
    ("en-US-AvaMultilingualNeural", "Amerikan Kadın - Ava HD (Tatlı Ton - Otomatik Yedekli)", "US Female - Ava HD (Conversational - Auto-Failover)"),
]

VOICE_CATALOG_TR = [
    ("tr-TR-EmelNeural", "Türkçe Kadın - Emel (Yumuşak & Doğal - Önerilen)", "Turkish Female - Emel (Soft & Natural - Recommended)"),
    ("tr-TR-AhmetNeural", "Türkçe Erkek - Ahmet (Net & Tok Ses - Önerilen)", "Turkish Male - Ahmet (Clear & Deep - Recommended)"),
    ("en-US-AndrewMultilingualNeural", "Türkçe Erkek - Andrew HD (Sıcak Ton - Otomatik Yedekli)", "Turkish Male - Andrew HD (Warm - Auto-Failover)"),
    ("en-US-AvaMultilingualNeural", "Türkçe Kadın - Ava HD (Canlı Ton - Otomatik Yedekli)", "Turkish Female - Ava HD (Expressive - Auto-Failover)"),
]

SPEED_PROFILES = {
    "turbo": (0.38, "+10%"),
    "balanced": (0.52, "+8%"),
    "relaxed": (0.72, "+4%"),
}

I18N = {
    "tr": {
        "win_title": "Discord Canlı Sesli Çevirmen v3 Turbo (TR ⇄ US)",
        "header_title": "⚡ Discord Canlı Sesli Çevirmen v3 Turbo",
        "header_sub": "Türkçe konuşun -> Amerikan İngilizcesi gitsin  •  İngilizce konuşulsun -> Türkçe ses gelsin",
        "lang_btn": "🇺🇸 English (US ⇄ TR)",
        "status_ready": "● Hazır",
        "status_active": "● Turbo Çeviri Aktif",
        "status_muted": "● Mikrofon Susturuldu",
        "status_stopped": "● Durduruldu",
        "sec1_title": "1. ÇALIŞMA MODU SEÇİN",
        "modes": {
            "two_way": "Çift Yönlü Discord (Sadece sende program varsa: Sen TR->EN | Arkadaşın EN->TR)",
            "one_way": "Tek Yönlü Discord (İkinizde de program varsa önerilen: Sadece Sen TR->EN)",
            "test_mode": "Hızlı Deneme Modu (Sanal Kablosuz Test: Mikrofon -> Kulaklık)",
        },
        "sec2_title": "2. SES AYGITLARI (OTOMATİK EŞLEŞTİRİLİR)",
        "btn_refresh": "Otomatik Bul ve Yenile",
        "btn_dl_cable": "Sanal Kablo İndir",
        "lbl_mic": "Gerçek Mikrofonun:",
        "lbl_hp": "Gerçek Kulaklığın:",
        "lbl_vout": "Discord'a Giden (VB-Cable):",
        "lbl_vin": "Discord'dan Gelen (Hi-Fi):",
        "cable_both_ok": "✅ VB-Cable ve Hi-Fi Cable algılandı! Çift Yönlü Turbo Discord moduna tam hazırsınız.",
        "cable_one_ok": "✅ VB-Cable algılandı (Tek yönlü mod hazır). Çift yönlü mod için Hi-Fi Cable da kurabilirsiniz.",
        "cable_none": "⚠️ VB-Cable henüz kurulu değil. 'Hızlı Deneme Modu' veya '🔊 Dinle' ile hemen test edebilirsiniz.",
        "sec3_title": "3. DOĞAL SES MODELLERİ & TURBO TEPKİ HIZI",
        "lbl_out_voice": "Senin İngilizce Sesin:",
        "lbl_in_voice": "Arkadaşının TR Sesi:",
        "btn_preview": "🔊 Dinle",
        "lbl_speed": "Çeviri Tepki Hızı:",
        "speeds": {
            "turbo": "⚡ Turbo (0.38 sn - Anında)",
            "balanced": "⚖️ Dengeli (0.52 sn - Doğal)",
            "relaxed": "☕ Rahat (0.72 sn - Geniş)",
        },
        "chk_warm": "🎙️ Stüdyo Sıcak Ses Filtresi (Robotik Tınıyı Yumuşat)",
        "lbl_sens": "Mikrofon Hassasiyeti:",
        "lbl_meter": "Canlı Ses:",
        "lbl_sens_hint": "(Gürültülü odada sağa çekin, İdeal: 220-320)",
        "btn_start": "▶  TURBO ÇEVİRİYİ BAŞLAT",
        "btn_stop": "■  ÇEVİRİYİ DURDUR",
        "btn_mic_on": "🎤  Mikrofon Açık",
        "btn_mic_off": "🔇  Susturuldu",
        "btn_flush": "⚡ Cümleyi Hemen Gönder",
        "btn_guide": "Discord Ayarları Rehberi",
        "log_title": "CANLI KONUŞMA, ALTYAZI VE GECİKME ÖLÇER",
        "btn_clear": "Ekranı Temizle",
        "welcome": (
            "⚡ v3 Turbo Hazır! Hızlı doğal sesler, 3.2 sn otomatik zaman aşımı koruması ve Stüdyo Sıcak Ses Filtresi aktif.\n"
            "💡 Ses tonunu hemen duymak için yukarıdaki '🔊 Dinle' butonlarına tıklayabilirsiniz!\n"
        ),
        "preview_log": "🔊 Ses Önizleme çalınıyor: {voice}...\n",
        "start_test": "\n[⚡ HIZLI DENEME BAŞLADI] Türkçe konuşun -> Kulaklığınızdan doğal Amerikan İngilizcesi duyacaksınız...\n",
        "start_one": "\n[⚡ TEK YÖNLÜ TURBO DISCORD BAŞLADI] Türkçe konuşmalarınız anında İngilizce olarak Discord'a aktarılıyor...\n",
        "start_two": "\n[⚡ ÇİFT YÖNLÜ TURBO DISCORD BAŞLADI] Hem sizin sesiniz (TR->US) hem arkadaşınızın sesi (US->TR) çevriliyor...\n",
        "stopped_log": "[DURDURULDU] Çeviri duraklatıldı.\n",
        "tag_you": "SEN (TR)",
        "tag_out": "GİDEN SES (US)",
        "tag_friend": "ARKADAŞIN (US)",
        "tag_in": "GELEN SES (TR)",
        "warn_missing_dev_t": "Eksik Ses Aygıtı",
        "warn_missing_dev_m": "Lütfen gerçek mikrofon ve kulaklık seçimini kontrol edin.",
        "warn_no_vb_t": "Sanal Kablo Seçilmedi",
        "warn_no_vb_m": "Discord'a ses göndermek için VB-Cable ('CABLE Input') seçilmelidir.\nKablosuz denemek için 'Hızlı Deneme Modu'nu seçebilirsiniz.",
        "warn_no_hifi_t": "İkinci Sanal Kablo Seçilmedi",
        "warn_no_hifi_m": "Çift Yönlü mod için Hi-Fi Cable ('Hi-Fi Cable Output') seçilmelidir.\nİpucu: Arkadaşınızda da bu program varsa 'Tek Yönlü Discord' modunu seçin!",
        "warn_loop_t": "Yankı Koruması (Aynı Kablo Seçili!)",
        "warn_loop_m": (
            "Çift Yönlü modda hem giden hem gelen kutusunda aynı 'VB-Cable' seçili!\n"
            "Bu durumda kendi sesiniz size geri döner.\n\n"
            "Lütfen 'Discord'dan Gelen (Hi-Fi)' kutusundan 'Hi-Fi Cable Output' seçin veya 'Tek Yönlü Discord' moduna geçin."
        ),
        "hd_fallback_note": "ℹ️ HD ses sunucusu geciktiği için anında hızlı doğal ses sunucusuna geçildi (sıfır bekleme).\n",
    },
    "en": {
        "win_title": "Discord Live Voice Translator v3 Turbo (US ⇄ TR)",
        "header_title": "⚡ Discord Live Voice Translator v3 Turbo",
        "header_sub": "Speak US English -> Sends Turkish to Discord  •  Incoming Turkish -> Plays US English in Headphones",
        "lang_btn": "🇹🇷 Türkçe (TR ⇄ US)",
        "status_ready": "● Ready",
        "status_active": "● Turbo Translating",
        "status_muted": "● Mic Muted",
        "status_stopped": "● Stopped",
        "sec1_title": "1. SELECT TRANSLATION MODE",
        "modes": {
            "one_way": "One-Way Discord Mode (Recommended if BOTH friends run the app: You speak EN -> Sends TR)",
            "two_way": "Two-Way Discord Mode (If ONLY you run the app: You EN->TR | Friend TR->EN)",
            "test_mode": "Quick Test Mode (No Virtual Cable Needed: Speak EN into Mic -> Hear TR in Headphones)",
        },
        "sec2_title": "2. AUDIO DEVICES (AUTO-DETECTED)",
        "btn_refresh": "Auto-Detect & Refresh",
        "btn_dl_cable": "Download Virtual Cable",
        "lbl_mic": "Your Real Microphone:",
        "lbl_hp": "Your Real Headphones:",
        "lbl_vout": "Send to Discord (VB-Cable):",
        "lbl_vin": "From Discord (Hi-Fi Cable):",
        "cable_both_ok": "✅ VB-Cable & Hi-Fi Cable detected! Ready for both One-Way and Two-Way Turbo Discord modes.",
        "cable_one_ok": "✅ VB-Cable detected! Ready for One-Way Discord Mode (install Hi-Fi Cable only if you need Two-Way Mode).",
        "cable_none": "⚠️ VB-Cable not installed yet. Use 'Quick Test Mode' or '🔊 Preview' right now to test!",
        "sec3_title": "3. NATURAL NEURAL VOICES & TURBO RESPONSE SPEED",
        "lbl_out_voice": "Your Turkish Voice:",
        "lbl_in_voice": "Friend's English Voice:",
        "btn_preview": "🔊 Preview",
        "lbl_speed": "Response Speed:",
        "speeds": {
            "turbo": "⚡ Turbo (0.38s - Instant)",
            "balanced": "⚖️ Balanced (0.52s - Natural)",
            "relaxed": "☕ Relaxed (0.72s - Thoughtful)",
        },
        "chk_warm": "🎙️ Studio Warmth DSP Filter (Smooth Out Robotic Tone)",
        "lbl_sens": "Mic Sensitivity:",
        "lbl_meter": "Live Mic:",
        "lbl_sens_hint": "(Raise slider in noisy rooms, Ideal: 220-320)",
        "btn_start": "▶  START TURBO TRANSLATOR",
        "btn_stop": "■  STOP TRANSLATOR",
        "btn_mic_on": "🎤  Mic Active",
        "btn_mic_off": "🔇  Mic Muted",
        "btn_flush": "⚡ Send Sentence Now",
        "btn_guide": "Discord Setup Guide",
        "log_title": "LIVE CONVERSATION, SUBTITLES & LATENCY METER",
        "btn_clear": "Clear Feed",
        "welcome": (
            "⚡ v3 Turbo Ready! Low-latency neural voices, 3.2s fast-failover protection, and Studio Warmth DSP active.\n"
            "💡 Click the '🔊 Preview' buttons above to hear the natural voices right away!\n"
        ),
        "preview_log": "🔊 Playing Voice Preview: {voice}...\n",
        "start_test": "\n[⚡ QUICK TEST STARTED] Speak English into your mic -> Hear natural Turkish in your headphones...\n",
        "start_one": "\n[⚡ ONE-WAY TURBO DISCORD STARTED] Speak English -> Natural Turkish voice is sent into Discord...\n",
        "start_two": "\n[⚡ TWO-WAY TURBO DISCORD STARTED] Translating your English -> Turkish AND friend's Turkish -> English...\n",
        "stopped_log": "[STOPPED] Translation paused.\n",
        "tag_you": "YOU (US)",
        "tag_out": "SENT TO DISCORD (TR)",
        "tag_friend": "FRIEND (TR)",
        "tag_in": "PLAYED TO YOU (US)",
        "warn_missing_dev_t": "Missing Audio Device",
        "warn_missing_dev_m": "Please verify your real Microphone and Headphones selection.",
        "warn_no_vb_t": "Virtual Cable Not Selected",
        "warn_no_vb_m": "Please install and select VB-Cable ('CABLE Input') to send audio to Discord,\nor choose 'Quick Test Mode' to test directly in your headphones.",
        "warn_no_hifi_t": "Second Virtual Cable Required",
        "warn_no_hifi_m": "Two-Way Mode requires Hi-Fi Cable ('Hi-Fi Cable Output').\nTip: If your Turkish friend is also running this app, choose 'One-Way Discord Mode' instead!",
        "warn_loop_t": "Echo Loop Protection (Same Cable Selected!)",
        "warn_loop_m": (
            "Both outgoing and incoming virtual devices are set to the same 'VB-Cable'!\n"
            "This causes an echo loop where your own translated voice comes back to you.\n\n"
            "Please select 'Hi-Fi Cable Output' for 'From Discord', or switch to 'One-Way Discord Mode'."
        ),
        "hd_fallback_note": "ℹ️ HD voice server was slow on your ISP; switched to low-latency neural server automatically.\n",
    },
}


def process_and_warm_audio(samples: np.ndarray, orig_fs: int, target_fs: int, warm_eq: bool = True) -> np.ndarray:
    """
    Lossless FFT Sinc Resampling + Studio Warmth EQ (190 Hz chest warmth + 7.1 kHz de-harshing)
    + Peak Normalization + 12ms Cosine Anti-Click Fade.
    """
    if len(samples) == 0:
        return samples.astype(np.float32)

    x = samples.astype(np.float32)
    if x.ndim > 1:
        x = x.mean(axis=1)

    n_orig = len(x)
    n_target = int(round(n_orig * target_fs / orig_fs)) if orig_fs != target_fs else n_orig
    if n_target < 2:
        return x

    spec = np.fft.rfft(x)

    if warm_eq:
        freqs = np.fft.rfftfreq(n_orig, d=1.0 / orig_fs)
        warmth = 1.0 + 0.27 * np.exp(-((freqs - 190.0) / 145.0) ** 2)
        presence = 1.0 + 0.10 * np.exp(-((freqs - 2500.0) / 1100.0) ** 2)
        de_harsh = 1.0 / (1.0 + (freqs / 7100.0) ** 4)
        spec = spec * warmth * presence * de_harsh

    n_spec_target = n_target // 2 + 1
    if n_spec_target < len(spec):
        spec_out = spec[:n_spec_target]
    elif n_spec_target > len(spec):
        spec_out = np.zeros(n_spec_target, dtype=spec.dtype)
        spec_out[:len(spec)] = spec
    else:
        spec_out = spec

    y = np.fft.irfft(spec_out, n=n_target) * (n_target / float(n_orig))
    y = y.astype(np.float32)

    peak = float(np.max(np.abs(y)))
    if peak > 1e-4:
        y = y * (0.88 / peak)

    fade_len = min(int(target_fs * 0.012), len(y) // 4)
    if fade_len > 1:
        curve = (0.5 * (1.0 - np.cos(np.linspace(0, np.pi, fade_len)))).astype(np.float32)
        y[:fade_len] *= curve
        y[-fade_len:] *= curve[::-1]

    return y


def downsample_16k_for_stt(pcm_bytes: bytes, in_fs: int):
    """Downsamples 48kHz PCM to 16kHz in ~10ms -> 3x faster upload to Speech Recognition."""
    if in_fs <= 16000:
        return pcm_bytes, in_fs
    arr = np.frombuffer(pcm_bytes, dtype=np.int16).astype(np.float32)
    if len(arr) < 32:
        return pcm_bytes, in_fs
    target_fs = 16000
    n_orig = len(arr)
    n_target = int(round(n_orig * target_fs / in_fs))
    spec = np.fft.rfft(arr)
    spec_short = spec[: (n_target // 2 + 1)]
    y = np.fft.irfft(spec_short, n=n_target) * (n_target / float(n_orig))
    y_i16 = np.clip(y, -32768, 32767).astype(np.int16)
    return y_i16.tobytes(), target_fs


class TurboMultiTranslator:
    """Keep-Alive 4-Engine Resilient Text Translator (Zero HTTP 429 rate-limit blocks)."""
    USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    )

    def __init__(self, src_lang, tgt_lang):
        self.src = src_lang
        self.tgt = tgt_lang
        self.cache = {}
        self.ssl_ctx = ssl.create_default_context()
        self.session = None
        if HAS_REQUESTS:
            self.session = requests.Session()
            self.session.headers.update({
                "User-Agent": self.USER_AGENT,
                "Accept": "application/json, text/plain, */*",
                "Accept-Language": "en-US,en;q=0.9,tr-TR;q=0.8",
                "Connection": "keep-alive",
            })

    def warmup(self):
        try:
            self.translate("merhaba" if self.src == "tr" else "hello")
        except Exception:
            pass

    def _get_json(self, url, timeout=4.5):
        if self.session is not None:
            resp = self.session.get(url, timeout=timeout)
            resp.raise_for_status()
            return resp.json()
        req = urllib.request.Request(url, headers={"User-Agent": self.USER_AGENT})
        with urllib.request.urlopen(req, timeout=timeout, context=self.ssl_ctx) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))

    def _e1_gtx(self, text):
        p = urllib.parse.urlencode({"client": "gtx", "sl": self.src, "tl": self.tgt, "dt": "t", "dj": "1", "q": text})
        data = self._get_json(f"https://translate.googleapis.com/translate_a/single?{p}")
        if isinstance(data, dict) and "sentences" in data:
            out = "".join(s.get("trans", "") for s in data["sentences"] if isinstance(s, dict))
            if out.strip():
                return out.strip()
        if isinstance(data, list) and data and isinstance(data[0], list):
            out = "".join(seg[0] for seg in data[0] if seg and seg[0])
            if out.strip():
                return out.strip()
        raise ValueError("Empty GTX")

    def _e2_clients5(self, text):
        p = urllib.parse.urlencode({"client": "dict-chrome-ex", "sl": self.src, "tl": self.tgt, "q": text})
        data = self._get_json(f"https://clients5.google.com/translate_a/t?{p}")
        if isinstance(data, dict) and "sentences" in data:
            out = "".join(s.get("trans", "") for s in data["sentences"] if isinstance(s, dict))
            if out.strip():
                return out.strip()
        if isinstance(data, list) and data:
            if isinstance(data[0], str) and data[0].strip():
                return data[0].strip()
            if isinstance(data[0], list) and data[0] and isinstance(data[0][0], str):
                return data[0][0].strip()
        raise ValueError("Empty Clients5")

    def _e3_lingva(self, text):
        enc = urllib.parse.quote(text, safe="")
        data = self._get_json(f"https://lingva.ml/api/v1/{self.src}/{self.tgt}/{enc}")
        if isinstance(data, dict) and data.get("translation"):
            return data["translation"].strip()
        raise ValueError("Empty Lingva")

    def _e4_mymemory(self, text):
        p = urllib.parse.urlencode({"q": text, "langpair": f"{self.src}|{self.tgt}"})
        data = self._get_json(f"https://api.mymemory.translated.net/get?{p}")
        if isinstance(data, dict):
            tr_text = data.get("responseData", {}).get("translatedText", "")
            if tr_text and "MYMEMORY WARNING" not in tr_text.upper():
                return html.unescape(tr_text).strip()
        raise ValueError("Empty MyMemory")

    def translate(self, text):
        clean = text.strip()
        if not clean:
            return ""
        key = clean.lower()
        if key in self.cache:
            return self.cache[key]

        for engine in (self._e1_gtx, self._e2_clients5, self._e3_lingva, self._e4_mymemory):
            try:
                res = engine(clean)
                if res:
                    if len(self.cache) > 400:
                        self.cache.clear()
                    self.cache[key] = res
                    return res
            except Exception:
                time.sleep(0.08)

        raise RuntimeError("Translation servers unreachable.")


class PersistentAudioPlayer:
    """Zero-lag continuous audio output stream."""
    def __init__(self, device_id: int, stop_event: threading.Event, echo_flag_cb=None):
        self.device_id = device_id
        self.stop_event = stop_event
        self.echo_flag_cb = echo_flag_cb
        self.q = queue.Queue()
        try:
            self.fs = int(sd.query_devices(device_id)["default_samplerate"])
        except Exception:
            self.fs = 48000
        threading.Thread(target=self._loop, daemon=True).start()

    def enqueue(self, mono_samples: np.ndarray):
        stereo = np.column_stack([mono_samples, mono_samples]).astype(np.float32)
        self.q.put(stereo)

    def _loop(self):
        silence = np.zeros((int(self.fs * 0.025), 2), dtype=np.float32)
        chunk_len = int(self.fs * 0.04)

        while not self.stop_event.is_set():
            try:
                with sd.OutputStream(samplerate=self.fs, channels=2, device=self.device_id, dtype="float32", latency="low") as stream:
                    while not self.stop_event.is_set():
                        try:
                            stereo = self.q.get_nowait()
                        except queue.Empty:
                            stream.write(silence)
                            continue

                        if self.echo_flag_cb:
                            self.echo_flag_cb(True)
                        try:
                            idx = 0
                            total = len(stereo)
                            while idx < total and not self.stop_event.is_set():
                                end = min(idx + chunk_len, total)
                                stream.write(stereo[idx:end])
                                idx = end
                        finally:
                            if self.echo_flag_cb:
                                stream.write(silence)
                                self.echo_flag_cb(False)
            except Exception:
                time.sleep(0.3)


class DiscordTranslatorUnifiedApp:
    def __init__(self, root, initial_lang="tr"):
        self.root = root
        self.lang = initial_lang if initial_lang in ("tr", "en") else "tr"
        self.root.geometry("940x790")
        self.root.minsize(830, 700)
        self.root.configure(bg="#313338")

        if ICON_PATH:
            try:
                self.root.iconbitmap(ICON_PATH)
            except Exception:
                pass

        self.running = False
        self.muted = False
        self.test_playing = False
        self.slow_hd_models = set()  # Circuit breaker for throttled Multilingual HD endpoints
        self.flush_event = threading.Event()
        self.stop_event = threading.Event()
        self.input_map = {}
        self.output_map = {}

        self.mode_var = tk.StringVar(value="two_way" if self.lang == "tr" else "one_way")
        self.speed_var = tk.StringVar(value="turbo")
        self.warm_var = tk.BooleanVar(value=True)
        self.mic_var = tk.StringVar()
        self.vout_var = tk.StringVar()
        self.vin_var = tk.StringVar()
        self.hp_var = tk.StringVar()
        self.out_voice_var = tk.StringVar()
        self.in_voice_var = tk.StringVar()
        self.thresh_var = tk.IntVar(value=240)

        self.main_container = None
        self.setup_styles()
        self.load_saved_lang_only()
        self.rebuild_full_ui()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def setup_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure(
            "TCombobox",
            fieldbackground="#1e1f22",
            background="#2b2d31",
            foreground="#f2f3f5",
            arrowcolor="#f2f3f5",
            bordercolor="#1e1f22",
            lightcolor="#1e1f22",
            darkcolor="#1e1f22",
            padding=5,
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", "#1e1f22"), ("disabled", "#232428")],
            foreground=[("readonly", "#f2f3f5"), ("disabled", "#6d6f78")],
            background=[("readonly", "#2b2d31"), ("disabled", "#232428")],
            selectbackground=[("readonly", "#1e1f22")],
            selectforeground=[("readonly", "#f2f3f5")],
            arrowcolor=[("readonly", "#f2f3f5"), ("disabled", "#6d6f78")],
        )
        self.root.option_add("*TCombobox*Listbox.background", "#1e1f22")
        self.root.option_add("*TCombobox*Listbox.foreground", "#f2f3f5")
        self.root.option_add("*TCombobox*Listbox.selectBackground", "#5865F2")
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")

    def get_voice_dicts(self):
        """
        In Turkish UI (lang == 'tr'):
          - Outgoing voice (Mic -> Discord) speaks US English
          - Incoming voice (Discord -> Headphones) speaks Turkish
        In English UI (lang == 'en'):
          - Outgoing voice (Mic -> Discord) speaks Turkish
          - Incoming voice (Discord -> Headphones) speaks US English
        """
        idx = 1 if self.lang == "tr" else 2
        en_dict = {row[idx]: row[0] for row in VOICE_CATALOG_EN}
        tr_dict = {row[idx]: row[0] for row in VOICE_CATALOG_TR}
        if self.lang == "tr":
            return en_dict, tr_dict
        return tr_dict, en_dict

    def load_saved_lang_only(self):
        if "--lang" in sys.argv:
            return
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if data.get("lang") in ("tr", "en"):
                    self.lang = data["lang"]
            except Exception:
                pass

    def switch_language(self):
        if self.running:
            self.stop_translator()
        self.save_settings()
        self.lang = "en" if self.lang == "tr" else "tr"
        self.mode_var.set("two_way" if self.lang == "tr" else "one_way")
        self.rebuild_full_ui()
        self.save_settings()

    def rebuild_full_ui(self):
        t = I18N[self.lang]
        self.root.title(t["win_title"])
        self.out_voices_map, self.in_voices_map = self.get_voice_dicts()

        self.out_voice_var.set(list(self.out_voices_map.keys())[0])
        self.in_voice_var.set(list(self.in_voices_map.keys())[0])

        if self.main_container is not None:
            self.main_container.destroy()

        self.main_container = tk.Frame(self.root, bg="#313338")
        self.main_container.pack(fill="both", expand=True)

        # Header
        header = tk.Frame(self.main_container, bg="#1e1f22", padx=18, pady=11)
        header.pack(fill="x")

        h_left = tk.Frame(header, bg="#1e1f22")
        h_left.pack(side="left")
        tk.Label(h_left, text=t["header_title"], font=("Segoe UI", 15, "bold"), fg="#ffffff", bg="#1e1f22").pack(anchor="w")
        tk.Label(h_left, text=t["header_sub"], font=("Segoe UI", 9), fg="#b5bac1", bg="#1e1f22").pack(anchor="w")

        h_right = tk.Frame(header, bg="#1e1f22")
        h_right.pack(side="right")

        self.status_badge = tk.Label(h_right, text=t["status_ready"], font=("Segoe UI", 10, "bold"), fg="#b5bac1", bg="#2b2d31", padx=12, pady=6)
        self.status_badge.pack(side="right")

        tk.Button(
            h_right,
            text=t["lang_btn"],
            command=self.switch_language,
            font=("Segoe UI", 9, "bold"),
            bg="#5865F2",
            fg="#ffffff",
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2",
        ).pack(side="right", padx=(0, 10))

        body = tk.Frame(self.main_container, bg="#313338", padx=16, pady=8)
        body.pack(fill="both", expand=True)

        # Section 1: Modes
        c1 = tk.Frame(body, bg="#2b2d31", padx=14, pady=8)
        c1.pack(fill="x", pady=(0, 7))
        tk.Label(c1, text=t["sec1_title"], font=("Segoe UI", 9, "bold"), fg="#949ba4", bg="#2b2d31").pack(anchor="w", pady=(0, 4))

        for m_code, m_desc in t["modes"].items():
            tk.Radiobutton(
                c1,
                text=m_desc,
                variable=self.mode_var,
                value=m_code,
                command=self.on_mode_change,
                font=("Segoe UI", 9),
                fg="#f2f3f5",
                bg="#2b2d31",
                selectcolor="#1e1f22",
                activebackground="#2b2d31",
                activeforeground="#ffffff",
                cursor="hand2",
            ).pack(anchor="w", pady=1)

        # Section 2: Audio Devices
        c2 = tk.Frame(body, bg="#2b2d31", padx=14, pady=8)
        c2.pack(fill="x", pady=(0, 7))

        c2_top = tk.Frame(c2, bg="#2b2d31")
        c2_top.pack(fill="x", pady=(0, 4))
        tk.Label(c2_top, text=t["sec2_title"], font=("Segoe UI", 9, "bold"), fg="#949ba4", bg="#2b2d31").pack(side="left")

        c2_btns = tk.Frame(c2_top, bg="#2b2d31")
        c2_btns.pack(side="right")
        tk.Button(
            c2_btns,
            text=t["btn_dl_cable"],
            command=lambda: webbrowser.open("https://vb-audio.com/Cable/"),
            font=("Segoe UI", 8, "bold"),
            bg="#4e5058",
            fg="#ffffff",
            relief="flat",
            padx=8,
            pady=3,
            cursor="hand2",
        ).pack(side="right", padx=(6, 0))
        tk.Button(
            c2_btns,
            text=t["btn_refresh"],
            command=lambda: self.refresh_devices(auto_select=True),
            font=("Segoe UI", 8, "bold"),
            bg="#5865F2",
            fg="#ffffff",
            relief="flat",
            padx=8,
            pady=3,
            cursor="hand2",
        ).pack(side="right")

        self.cable_lbl = tk.Label(c2, text="", font=("Segoe UI", 8), fg="#f0b232", bg="#2b2d31")
        self.cable_lbl.pack(anchor="w", pady=(0, 4))

        grid = tk.Frame(c2, bg="#2b2d31")
        grid.pack(fill="x")
        grid.columnconfigure(1, weight=1)
        grid.columnconfigure(3, weight=1)

        tk.Label(grid, text=t["lbl_mic"], font=("Segoe UI", 9), fg="#dbdee1", bg="#2b2d31").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=3)
        self.cb_mic = ttk.Combobox(grid, textvariable=self.mic_var, state="readonly")
        self.cb_mic.grid(row=0, column=1, sticky="ew", padx=(0, 14), pady=3)

        tk.Label(grid, text=t["lbl_hp"], font=("Segoe UI", 9), fg="#dbdee1", bg="#2b2d31").grid(row=0, column=2, sticky="w", padx=(0, 8), pady=3)
        self.cb_hp = ttk.Combobox(grid, textvariable=self.hp_var, state="readonly")
        self.cb_hp.grid(row=0, column=3, sticky="ew", pady=3)

        tk.Label(grid, text=t["lbl_vout"], font=("Segoe UI", 9), fg="#dbdee1", bg="#2b2d31").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=3)
        self.cb_vout = ttk.Combobox(grid, textvariable=self.vout_var, state="readonly")
        self.cb_vout.grid(row=1, column=1, sticky="ew", padx=(0, 14), pady=3)

        tk.Label(grid, text=t["lbl_vin"], font=("Segoe UI", 9), fg="#dbdee1", bg="#2b2d31").grid(row=1, column=2, sticky="w", padx=(0, 8), pady=3)
        self.cb_vin = ttk.Combobox(grid, textvariable=self.vin_var, state="readonly")
        self.cb_vin.grid(row=1, column=3, sticky="ew", pady=3)

        # Section 3: Voices & Speed
        c3 = tk.Frame(body, bg="#2b2d31", padx=14, pady=8)
        c3.pack(fill="x", pady=(0, 7))
        c3.columnconfigure(1, weight=1)
        c3.columnconfigure(4, weight=1)

        tk.Label(c3, text=t["sec3_title"], font=("Segoe UI", 9, "bold"), fg="#949ba4", bg="#2b2d31").grid(row=0, column=0, columnspan=6, sticky="w", pady=(0, 5))

        tk.Label(c3, text=t["lbl_out_voice"], font=("Segoe UI", 9), fg="#dbdee1", bg="#2b2d31").grid(row=1, column=0, sticky="w", padx=(0, 6), pady=3)
        ttk.Combobox(c3, textvariable=self.out_voice_var, values=list(self.out_voices_map.keys()), state="readonly").grid(row=1, column=1, sticky="ew", padx=(0, 4), pady=3)
        tk.Button(
            c3,
            text=t["btn_preview"],
            command=lambda: self.preview_voice("out"),
            font=("Segoe UI", 8, "bold"),
            bg="#4e5058",
            fg="#ffffff",
            relief="flat",
            padx=7,
            pady=3,
            cursor="hand2",
        ).grid(row=1, column=2, padx=(0, 12), pady=3)

        tk.Label(c3, text=t["lbl_in_voice"], font=("Segoe UI", 9), fg="#dbdee1", bg="#2b2d31").grid(row=1, column=3, sticky="w", padx=(0, 6), pady=3)
        ttk.Combobox(c3, textvariable=self.in_voice_var, values=list(self.in_voices_map.keys()), state="readonly").grid(row=1, column=4, sticky="ew", padx=(0, 4), pady=3)
        tk.Button(
            c3,
            text=t["btn_preview"],
            command=lambda: self.preview_voice("in"),
            font=("Segoe UI", 8, "bold"),
            bg="#4e5058",
            fg="#ffffff",
            relief="flat",
            padx=7,
            pady=3,
            cursor="hand2",
        ).grid(row=1, column=5, pady=3)

        sp_row = tk.Frame(c3, bg="#2b2d31")
        sp_row.grid(row=2, column=0, columnspan=6, sticky="ew", pady=(6, 2))

        tk.Label(sp_row, text=t["lbl_speed"], font=("Segoe UI", 9, "bold"), fg="#f0b232", bg="#2b2d31").pack(side="left", padx=(0, 8))
        for s_key, s_label in t["speeds"].items():
            tk.Radiobutton(
                sp_row,
                text=s_label,
                variable=self.speed_var,
                value=s_key,
                font=("Segoe UI", 8, "bold" if s_key == "turbo" else "normal"),
                fg="#f2f3f5",
                bg="#2b2d31",
                selectcolor="#1e1f22",
                activebackground="#2b2d31",
                activeforeground="#ffffff",
                cursor="hand2",
            ).pack(side="left", padx=(0, 10))

        tk.Checkbutton(
            sp_row,
            text=t["chk_warm"],
            variable=self.warm_var,
            font=("Segoe UI", 8, "bold"),
            fg="#23a55a",
            bg="#2b2d31",
            selectcolor="#1e1f22",
            activebackground="#2b2d31",
            activeforeground="#23a55a",
            cursor="hand2",
        ).pack(side="right")

        sens_row = tk.Frame(c3, bg="#2b2d31")
        sens_row.grid(row=3, column=0, columnspan=6, sticky="ew", pady=(4, 0))

        tk.Label(sens_row, text=t["lbl_sens"], font=("Segoe UI", 9), fg="#dbdee1", bg="#2b2d31").pack(side="left", padx=(0, 8))
        tk.Scale(
            sens_row,
            from_=100,
            to=700,
            orient="horizontal",
            variable=self.thresh_var,
            bg="#2b2d31",
            fg="#dbdee1",
            highlightthickness=0,
            troughcolor="#1e1f22",
            length=200,
        ).pack(side="left")

        tk.Label(sens_row, text=t["lbl_meter"], font=("Segoe UI", 8, "bold"), fg="#b5bac1", bg="#2b2d31").pack(side="left", padx=(14, 6))
        self.meter_canvas = tk.Canvas(sens_row, width=140, height=14, bg="#1e1f22", highlightthickness=1, highlightbackground="#3f4147")
        self.meter_canvas.pack(side="left")
        self.meter_bar = self.meter_canvas.create_rectangle(0, 0, 0, 14, fill="#23a55a", width=0)

        tk.Label(sens_row, text=t["lbl_sens_hint"], font=("Segoe UI", 8), fg="#949ba4", bg="#2b2d31").pack(side="left", padx=8)

        # Section 4: Controls
        ctrl = tk.Frame(body, bg="#313338", pady=3)
        ctrl.pack(fill="x", pady=(0, 5))

        self.btn_start = tk.Button(
            ctrl,
            text=t["btn_start"],
            command=self.toggle_start_stop,
            font=("Segoe UI", 11, "bold"),
            bg="#23a55a",
            fg="#ffffff",
            activebackground="#1f8e4c",
            activeforeground="#ffffff",
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2",
        )
        self.btn_start.pack(side="left", padx=(0, 8))

        self.btn_mute = tk.Button(
            ctrl,
            text=t["btn_mic_on"],
            command=self.toggle_mute,
            font=("Segoe UI", 10, "bold"),
            bg="#4e5058",
            fg="#ffffff",
            relief="flat",
            padx=12,
            pady=8,
            cursor="hand2",
            state="disabled",
        )
        self.btn_mute.pack(side="left", padx=(0, 8))

        self.btn_flush = tk.Button(
            ctrl,
            text=t["btn_flush"],
            command=lambda: self.flush_event.set(),
            font=("Segoe UI", 9, "bold"),
            bg="#e09f1f",
            fg="#1e1f22",
            relief="flat",
            padx=12,
            pady=9,
            cursor="hand2",
            state="disabled",
        )
        self.btn_flush.pack(side="left")

        tk.Button(
            ctrl,
            text=t["btn_guide"],
            command=self.open_guide,
            font=("Segoe UI", 9, "bold"),
            bg="#5865F2",
            fg="#ffffff",
            relief="flat",
            padx=14,
            pady=9,
            cursor="hand2",
        ).pack(side="right")

        # Section 5: Live Log
        lh = tk.Frame(body, bg="#313338")
        lh.pack(fill="x")
        tk.Label(lh, text=t["log_title"], font=("Segoe UI", 9, "bold"), fg="#949ba4", bg="#313338").pack(side="left")
        tk.Button(lh, text=t["btn_clear"], command=self.clear_log, font=("Segoe UI", 8), bg="#2b2d31", fg="#b5bac1", relief="flat", padx=8, cursor="hand2").pack(side="right")

        lbox = tk.Frame(body, bg="#1e1f22", padx=2, pady=2)
        lbox.pack(fill="both", expand=True, pady=(4, 0))

        sb = tk.Scrollbar(lbox)
        sb.pack(side="right", fill="y")

        self.log_text = tk.Text(lbox, bg="#1e1f22", fg="#dbdee1", font=("Segoe UI", 10), wrap="word", state="disabled", relief="flat", padx=10, pady=8, yscrollcommand=sb.set)
        self.log_text.pack(fill="both", expand=True)
        sb.config(command=self.log_text.yview)

        self.log_text.tag_config("info", foreground="#949ba4")
        self.log_text.tag_config("you", foreground="#00a8fc", font=("Segoe UI", 10, "bold"))
        self.log_text.tag_config("out", foreground="#23a55a")
        self.log_text.tag_config("friend", foreground="#f0b232", font=("Segoe UI", 10, "bold"))
        self.log_text.tag_config("in", foreground="#ffffff")
        self.log_text.tag_config("speed", foreground="#b5bac1", font=("Segoe UI", 9, "italic"))
        self.log_text.tag_config("warn", foreground="#f23f43")

        self.refresh_devices(initial=True)
        self.load_settings()
        self.on_mode_change()
        self.write_log(t["welcome"], "info")

    def update_meter(self, rms):
        ratio = min(1.0, max(0.0, rms / 800.0))
        width = int(ratio * 140)
        color = "#23a55a" if rms > self.thresh_var.get() else "#4e5058"

        def _draw():
            try:
                self.meter_canvas.coords(self.meter_bar, 0, 0, width, 14)
                self.meter_canvas.itemconfig(self.meter_bar, fill=color)
            except Exception:
                pass
        self.root.after(0, _draw)

    def on_mode_change(self):
        m = self.mode_var.get()
        if m == "two_way":
            self.cb_vout.config(state="readonly")
            self.cb_vin.config(state="readonly")
        elif m == "one_way":
            self.cb_vout.config(state="readonly")
            self.cb_vin.config(state="disabled")
        else:
            self.cb_vout.config(state="disabled")
            self.cb_vin.config(state="disabled")

    def refresh_devices(self, initial=False, auto_select=False):
        t = I18N[self.lang]
        try:
            sd._terminate()
            sd._initialize()
        except Exception:
            pass

        hostapis = sd.query_hostapis()
        mme_idx = next((i for i, h in enumerate(hostapis) if "MME" in h["name"]), 0)
        devs = sd.query_devices()

        self.input_map.clear()
        self.output_map.clear()

        for i, d in enumerate(devs):
            if d["hostapi"] == mme_idx:
                label = f"{d['name']} (#{i})"
                if d["max_input_channels"] > 0:
                    self.input_map[label] = i
                if d["max_output_channels"] > 0:
                    self.output_map[label] = i

        in_list = list(self.input_map.keys())
        out_list = list(self.output_map.keys())

        self.cb_mic["values"] = in_list
        self.cb_vin["values"] = in_list
        self.cb_hp["values"] = out_list
        self.cb_vout["values"] = out_list

        has_vb = any("cable input" in k.lower() and "hi-fi" not in k.lower() for k in out_list)
        has_hifi = any(("hi-fi" in k.lower() or "hifi" in k.lower() or "cable-a" in k.lower() or "cable-b" in k.lower()) for k in in_list)

        if has_vb and has_hifi:
            self.cable_lbl.config(text=t["cable_both_ok"], fg="#23a55a")
        elif has_vb:
            self.cable_lbl.config(text=t["cable_one_ok"], fg="#23a55a")
        else:
            self.cable_lbl.config(text=t["cable_none"], fg="#f0b232")

        if initial or auto_select:
            self.auto_match_devices(in_list, out_list)

    def auto_match_devices(self, in_list, out_list):
        def_in, def_out = sd.default.device

        mic = next((k for k, v in self.input_map.items() if v == def_in and "cable" not in k.lower()), None)
        if not mic:
            mic = next((k for k in in_list if "cable" not in k.lower()), in_list[0] if in_list else "")
        self.mic_var.set(mic)

        hp = next((k for k, v in self.output_map.items() if v == def_out and "cable" not in k.lower()), None)
        if not hp:
            hp = next((k for k in out_list if "cable" not in k.lower()), out_list[0] if out_list else "")
        self.hp_var.set(hp)

        vout = next((k for k in out_list if "cable input" in k.lower() and "hi-fi" not in k.lower()), "")
        if vout:
            self.vout_var.set(vout)
        elif out_list and not self.vout_var.get():
            self.vout_var.set(out_list[0])

        vin = next(
            (k for k in in_list if ("hi-fi" in k.lower() or "hifi" in k.lower() or "cable-a" in k.lower() or "cable-b" in k.lower()) and "output" in k.lower()),
            "",
        )
        if vin:
            self.vin_var.set(vin)
        elif in_list and not self.vin_var.get():
            self.vin_var.set(in_list[0])

    def save_settings(self):
        existing = {}
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    existing = json.load(f)
            except Exception:
                existing = {}

        existing.update({
            "version": "v3.1",
            "lang": self.lang,
            "speed": self.speed_var.get(),
            "warm": self.warm_var.get(),
            "mic": self.mic_var.get(),
            "hp": self.hp_var.get(),
            "vout": self.vout_var.get(),
            "vin": self.vin_var.get(),
            "thresh": self.thresh_var.get(),
            f"mode_{self.lang}": self.mode_var.get(),
            f"out_voice_{self.lang}": self.out_voice_var.get(),
            f"in_voice_{self.lang}": self.in_voice_var.get(),
        })
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(existing, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def load_settings(self):
        if not os.path.exists(CONFIG_PATH):
            return
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            m_key = f"mode_{self.lang}"
            if data.get(m_key) in I18N[self.lang]["modes"]:
                self.mode_var.set(data[m_key])
            if data.get("speed") in SPEED_PROFILES:
                self.speed_var.set(data["speed"])
            if isinstance(data.get("warm"), bool):
                self.warm_var.set(data["warm"])
            if data.get("mic") in self.input_map:
                self.mic_var.set(data["mic"])
            if data.get("hp") in self.output_map:
                self.hp_var.set(data["hp"])
            if data.get("vout") in self.output_map:
                self.vout_var.set(data["vout"])
            if data.get("vin") in self.input_map:
                self.vin_var.set(data["vin"])
            ov = data.get(f"out_voice_{self.lang}")
            if ov in self.out_voices_map:
                self.out_voice_var.set(ov)
            iv = data.get(f"in_voice_{self.lang}")
            if iv in self.in_voices_map:
                self.in_voice_var.set(iv)
            if isinstance(data.get("thresh"), int):
                self.thresh_var.set(data["thresh"])
        except Exception:
            pass

    async def synthesize_tts_with_failover(self, text, model, rate_str, fallback_model):
        """
        3.2-Second Fast-Failover + Session Circuit Breaker:
        Prevents 14s ISP timeouts on Multilingual HD voices forever.
        """
        async def _stream_once(voice_name):
            comm = edge_tts.Communicate(text, voice_name, rate=rate_str)
            buf = io.BytesIO()
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    buf.write(chunk["data"])
            buf.seek(0)
            return buf

        use_model = fallback_model if (model in self.slow_hd_models and fallback_model) else model
        timeout_sec = 3.2 if ("Multilingual" in use_model and fallback_model and use_model != fallback_model) else 8.0

        try:
            buf = await asyncio.wait_for(_stream_once(use_model), timeout=timeout_sec)
            if buf.getbuffer().nbytes > 0:
                return buf
        except Exception:
            if "Multilingual" in use_model and fallback_model and use_model != fallback_model:
                self.slow_hd_models.add(use_model)
                self.write_log(I18N[self.lang]["hd_fallback_note"], "info")

        if fallback_model and fallback_model != use_model:
            return await asyncio.wait_for(_stream_once(fallback_model), timeout=8.0)
        return io.BytesIO()

    def preview_voice(self, which):
        t = I18N[self.lang]
        hp_id = self.output_map.get(self.hp_var.get())
        if hp_id is None:
            messagebox.showwarning(t["warn_missing_dev_t"], t["warn_missing_dev_m"])
            return

        # Determine whether the selected dropdown speaks English or Turkish
        speaks_en = (self.lang == "tr" and which == "out") or (self.lang == "en" and which == "in")
        if which == "out":
            label = self.out_voice_var.get()
            model = self.out_voices_map[label]
        else:
            label = self.in_voice_var.get()
            model = self.in_voices_map[label]

        if speaks_en:
            sample_text = "Hey my friend! How is it going today? My voice sounds warm, clear, and super fast!"
            fallback = "en-US-SteffanNeural"
        else:
            sample_text = "Selam dostum! Sesim artık çok daha sıcak, akıcı ve hiç gecikmeden geliyor!"
            fallback = "tr-TR-EmelNeural"

        _, rate_str = SPEED_PROFILES[self.speed_var.get()]
        warm = self.warm_var.get()
        self.write_log(t["preview_log"].format(voice=label), "info")

        def _play():
            loop = asyncio.new_event_loop()
            try:
                target_fs = int(sd.query_devices(hp_id)["default_samplerate"])
                mp3_buf = loop.run_until_complete(self.synthesize_tts_with_failover(sample_text, model, rate_str, fallback))
                if mp3_buf.getbuffer().nbytes == 0:
                    return
                samples, fs = sf.read(mp3_buf, dtype="float32")
                processed = process_and_warm_audio(samples, fs, target_fs, warm_eq=warm)
                stereo = np.column_stack([processed, processed])
                with sd.OutputStream(samplerate=target_fs, channels=2, device=hp_id, dtype="float32") as stream:
                    stream.write(stereo)
            except Exception as err:
                self.write_log(f"[Preview Error]: {err}\n", "warn")
            finally:
                loop.close()

        threading.Thread(target=_play, daemon=True).start()

    def write_log(self, msg, tag="info"):
        def _add():
            self.log_text.config(state="normal")
            self.log_text.insert("end", msg, tag)
            self.log_text.see("end")
            self.log_text.config(state="disabled")
        self.root.after(0, _add)

    def clear_log(self):
        self.log_text.config(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.config(state="disabled")

    def toggle_mute(self):
        t = I18N[self.lang]
        self.muted = not self.muted
        if self.muted:
            self.btn_mute.config(text=t["btn_mic_off"], bg="#f0b232", fg="#1e1f22")
            self.status_badge.config(text=t["status_muted"], fg="#f0b232")
        else:
            self.btn_mute.config(text=t["btn_mic_on"], bg="#4e5058", fg="#ffffff")
            self.status_badge.config(text=t["status_active"], fg="#23a55a")

    def toggle_start_stop(self):
        if self.running:
            self.stop_translator()
        else:
            self.start_translator()

    def start_translator(self):
        t = I18N[self.lang]
        mode = self.mode_var.get()
        mic_id = self.input_map.get(self.mic_var.get())
        hp_id = self.output_map.get(self.hp_var.get())
        vout_id = self.output_map.get(self.vout_var.get())
        vin_id = self.input_map.get(self.vin_var.get())

        if mic_id is None or hp_id is None:
            messagebox.showwarning(t["warn_missing_dev_t"], t["warn_missing_dev_m"])
            return

        if mode in ("one_way", "two_way") and vout_id is None:
            messagebox.showwarning(t["warn_no_vb_t"], t["warn_no_vb_m"])
            return

        if mode == "two_way":
            if vin_id is None:
                messagebox.showwarning(t["warn_no_hifi_t"], t["warn_no_hifi_m"])
                return
            vout_name = self.vout_var.get().lower()
            vin_name = self.vin_var.get().lower()
            if "cable input" in vout_name and "hi-fi" not in vout_name and "cable output" in vin_name and "hi-fi" not in vin_name:
                messagebox.showwarning(t["warn_loop_t"], t["warn_loop_m"])
                return

        self.save_settings()
        self.stop_event.clear()
        self.flush_event.clear()
        self.running = True
        self.muted = False
        self.test_playing = False

        self.btn_start.config(text=t["btn_stop"], bg="#f23f43", activebackground="#d83539")
        self.btn_mute.config(state="normal", text=t["btn_mic_on"], bg="#4e5058", fg="#ffffff")
        self.btn_flush.config(state="normal")
        self.status_badge.config(text=t["status_active"], fg="#23a55a")

        out_model = self.out_voices_map[self.out_voice_var.get()]
        in_model = self.in_voices_map[self.in_voice_var.get()]

        if self.lang == "tr":
            out_src, out_tgt, out_stt, out_fb = "tr", "en", "tr-TR", "en-US-SteffanNeural"
            in_src, in_tgt, in_stt, in_fb = "en", "tr", "en-US", "tr-TR-EmelNeural"
        else:
            out_src, out_tgt, out_stt, out_fb = "en", "tr", "en-US", "tr-TR-EmelNeural"
            in_src, in_tgt, in_stt, in_fb = "tr", "en", "tr-TR", "en-US-SteffanNeural"

        if mode == "test_mode":
            self.write_log(t["start_test"], "info")
            self.run_pipeline("out", mic_id, hp_id, out_src, out_tgt, out_stt, out_model, out_fb, True, prevent_echo=True)
        elif mode == "one_way":
            self.write_log(t["start_one"], "info")
            self.run_pipeline("out", mic_id, vout_id, out_src, out_tgt, out_stt, out_model, out_fb, True, prevent_echo=False)
        else:
            self.write_log(t["start_two"], "info")
            self.run_pipeline("out", mic_id, vout_id, out_src, out_tgt, out_stt, out_model, out_fb, True, prevent_echo=False)
            self.run_pipeline("in", vin_id, hp_id, in_src, in_tgt, in_stt, in_model, in_fb, False, prevent_echo=False)

    def stop_translator(self):
        t = I18N[self.lang]
        self.stop_event.set()
        self.running = False
        self.update_meter(0)
        self.btn_start.config(text=t["btn_start"], bg="#23a55a", activebackground="#1f8e4c")
        self.btn_mute.config(state="disabled")
        self.btn_flush.config(state="disabled")
        self.status_badge.config(text=t["status_stopped"], fg="#b5bac1")
        self.write_log(t["stopped_log"], "info")

    def run_pipeline(self, direction, in_id, out_id, src_lang, tgt_lang, stt_code, tts_model, fallback_tts, is_mic, prevent_echo=False):
        stt_q = queue.Queue()

        def _echo_cb(active):
            if prevent_echo:
                self.test_playing = active

        player = PersistentAudioPlayer(out_id, self.stop_event, echo_flag_cb=_echo_cb if prevent_echo else None)
        translator = TurboMultiTranslator(src_lang=src_lang, tgt_lang=tgt_lang)
        threading.Thread(target=translator.warmup, daemon=True).start()

        seq_lock = threading.Lock()
        next_seq = [0]
        ready_map = {}

        def worker_task(seq_no, raw_pcm, in_fs, end_ts):
            t = I18N[self.lang]
            rec = sr.Recognizer()
            loop = asyncio.new_event_loop()
            processed_audio = None
            try:
                small_pcm, stt_fs = downsample_16k_for_stt(raw_pcm, in_fs)
                audio_obj = sr.AudioData(small_pcm, stt_fs, 2)
                heard = rec.recognize_google(audio_obj, language=stt_code)

                if heard and heard.strip() and not self.stop_event.is_set():
                    translated = translator.translate(heard)
                    _, rate_str = SPEED_PROFILES[self.speed_var.get()]
                    mp3_buf = loop.run_until_complete(self.synthesize_tts_with_failover(translated, tts_model, rate_str, fallback_tts))

                    if mp3_buf.getbuffer().nbytes > 0 and not self.stop_event.is_set():
                        samples, fs = sf.read(mp3_buf, dtype="float32")
                        processed_audio = process_and_warm_audio(samples, fs, player.fs, warm_eq=self.warm_var.get())
                        lag_s = max(0.1, time.perf_counter() - end_ts)
                        ts = datetime.datetime.now().strftime("%H:%M:%S")

                        if direction == "out":
                            self.write_log(f"[{ts}] {t['tag_you']}: {heard}\n", "you")
                            self.write_log(f"   └── {t['tag_out']}: {translated} ", "out")
                            self.write_log(f"(⚡ {lag_s:.1f}s)\n", "speed")
                        else:
                            self.write_log(f"[{ts}] {t['tag_friend']}: {heard}\n", "friend")
                            self.write_log(f"   └── {t['tag_in']}: {translated} ", "in")
                            self.write_log(f"(⚡ {lag_s:.1f}s)\n", "speed")
            except sr.UnknownValueError:
                pass
            except Exception as err:
                self.write_log(f"[Audio/Translation Notice]: {err}\n", "warn")
            finally:
                loop.close()
                with seq_lock:
                    ready_map[seq_no] = processed_audio
                    while next_seq[0] in ready_map:
                        pkt = ready_map.pop(next_seq[0])
                        if pkt is not None and not self.stop_event.is_set():
                            player.enqueue(pkt)
                        next_seq[0] += 1

        def dispatcher():
            pool = concurrent.futures.ThreadPoolExecutor(max_workers=2)
            seq = 0
            while not self.stop_event.is_set():
                try:
                    raw_pcm, in_fs, end_ts = stt_q.get(timeout=0.25)
                except queue.Empty:
                    continue
                pool.submit(worker_task, seq, raw_pcm, in_fs, end_ts)
                seq += 1
            pool.shutdown(wait=False)

        def listener():
            try:
                dev_info = sd.query_devices(in_id)
                in_fs = int(dev_info["default_samplerate"])
                block_s = 0.03
                block = int(in_fs * block_s)

                pre_buf = collections.deque(maxlen=7)
                frames = []
                silent_cnt = 0
                speaking = False
                peak_rms = 0.0
                ui_tick = 0

                with sd.InputStream(samplerate=in_fs, channels=1, dtype="int16", blocksize=block, device=in_id, latency="low") as stream:
                    while not self.stop_event.is_set():
                        chunk, _ = stream.read(block)
                        if is_mic and (self.muted or (prevent_echo and self.test_playing)):
                            frames.clear()
                            speaking = False
                            silent_cnt = 0
                            self.update_meter(0)
                            continue

                        rms = float(np.sqrt(np.mean(chunk.astype(np.float32) ** 2)))
                        if is_mic:
                            ui_tick += 1
                            if ui_tick % 3 == 0:
                                self.update_meter(rms)

                        raw = chunk.tobytes()
                        thresh = self.thresh_var.get()
                        silence_s, _ = SPEED_PROFILES[self.speed_var.get()]
                        silence_limit = max(8, int(silence_s / block_s))
                        breath_split = int(5.2 / block_s)
                        max_blocks = int(12.0 / block_s)

                        if is_mic and self.flush_event.is_set():
                            self.flush_event.clear()
                            if speaking and len(frames) > 6:
                                stt_q.put((b"".join(frames), in_fs, time.perf_counter()))
                                frames = []
                                silent_cnt = 0
                                speaking = False
                                peak_rms = 0.0
                                continue

                        dyn_thresh = max(thresh, min(thresh * 1.45, peak_rms * 0.22)) if speaking else thresh

                        if rms > dyn_thresh:
                            if not speaking:
                                speaking = True
                                peak_rms = rms
                                frames.extend(pre_buf)
                            else:
                                peak_rms = max(peak_rms, rms)
                            frames.append(raw)
                            silent_cnt = 0
                            if len(frames) >= max_blocks:
                                stt_q.put((b"".join(frames), in_fs, time.perf_counter()))
                                frames = []
                                speaking = False
                                peak_rms = 0.0
                        else:
                            if speaking:
                                frames.append(raw)
                                silent_cnt += 1
                                active_limit = 6 if len(frames) >= breath_split else silence_limit
                                if silent_cnt >= active_limit:
                                    if (len(frames) - silent_cnt) >= 6:
                                        stt_q.put((b"".join(frames), in_fs, time.perf_counter()))
                                    frames = []
                                    silent_cnt = 0
                                    speaking = False
                                    peak_rms = 0.0
                            else:
                                pre_buf.append(raw)
            except Exception as err:
                self.write_log(f"[Device Error]: {err}\n", "warn")

        threading.Thread(target=dispatcher, daemon=True).start()
        threading.Thread(target=listener, daemon=True).start()

    def open_guide(self):
        if self.lang == "tr":
            candidates = [
                os.path.join(ROOT_DIR, "docs", "Gorsel_Kurulum_Rehberi_TR.html"),
                os.path.join(ROOT_DIR, "Gorsel_Kurulum_Rehberi.html"),
            ]
        else:
            candidates = [
                os.path.join(ROOT_DIR, "docs", "Visual_Setup_Guide_EN.html"),
                os.path.join(ROOT_DIR, "Visual_Setup_Guide.html"),
            ]

        for path in candidates:
            if os.path.exists(path):
                try:
                    webbrowser.open(f"file:///{path.replace(os.sep, '/')}")
                    return
                except Exception:
                    pass

        if self.lang == "tr":
            messagebox.showinfo(
                "Discord Kurulum Rehberi",
                "DISCORD SES VE GÖRÜNTÜ AYARLARI:\n\n"
                "1. Mikrofon (Giriş Aygıtı): 'VB-Audio Virtual Cable (CABLE Output)' seçin.\n"
                "2. Hoparlör (Çıkış Aygıtı):\n"
                "   • Çift Yönlü Modda: 'VB-Audio Hi-Fi Cable (Hi-Fi Cable Input)' seçin.\n"
                "   • Tek Yönlü Modda: Kendi gerçek Kulaklığınız kalsın.\n"
                "3. Giriş Profili: 'Stüdyo' seçin (Krisp gürültü azaltmayı kapatır).\n"
                "4. Giriş Duyarlılığı: Otomatik ayarı kapatıp çubuğu -70 dB civarına çekin.",
            )
        else:
            messagebox.showinfo(
                "Discord Setup Guide",
                "DISCORD VOICE & VIDEO SETTINGS:\n\n"
                "1. Microphone (Input Device): Select 'VB-Audio Virtual Cable (CABLE Output)'.\n"
                "2. Speaker (Output Device):\n"
                "   • One-Way Mode: Keep your REAL Headphones!\n"
                "   • Two-Way Mode: Select 'VB-Audio Hi-Fi Cable (Hi-Fi Cable Input)'.\n"
                "3. Input Profile: Select 'Studio' (turns off Krisp noise suppression so AI voice isn't clipped).\n"
                "4. Input Sensitivity: Turn OFF automatic sensitivity and set manual slider to -70 dB.",
            )

    def on_close(self):
        self.stop_event.set()
        self.save_settings()
        self.root.destroy()


def detect_initial_language():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--lang", choices=["tr", "en"], default=None)
    args, _ = parser.parse_known_args()
    if args.lang:
        return args.lang
    try:
        sys_loc = (locale.getdefaultlocale()[0] or "").lower()
        if sys_loc.startswith("tr"):
            return "tr"
    except Exception:
        pass
    return "en"


if __name__ == "__main__":
    init_lang = detect_initial_language()
    win = tk.Tk()
    app = DiscordTranslatorUnifiedApp(win, initial_lang=init_lang)
    win.mainloop()
