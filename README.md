<p align="center">
  <img src="docs/assets/banner.svg" alt="Discord Live Voice Translator v3 Turbo Banner" width="100%"/>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/Language-English_(US)-5865F2?style=for-the-badge" alt="English"/></a>
  <a href="README.tr.md"><img src="https://img.shields.io/badge/Dil-T%C3%BCrk%C3%A7e_(TR)-23a55a?style=for-the-badge" alt="Türkçe"/></a>
  <img src="https://img.shields.io/badge/Platform-Windows_10%2F11-0078D6?style=for-the-badge&logo=windows" alt="Windows"/>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/License-MIT-f0b232?style=for-the-badge" alt="MIT License"/>
</p>

> 🇺🇸 **You are viewing the English documentation.** | 🇹🇷 [**Türkçe Kurulum ve Kullanım Kılavuzu için buraya tıklayın (`README.tr.md`)**](README.tr.md)

**Discord Live Voice Translator v3 Turbo** is a free, unlimited, open-source desktop voice bridge for Windows that lets **US English** and **Turkish** speakers talk naturally in Discord voice channels in real time:

* **Speak US English** into your microphone $\rightarrow$ Your friend hears natural, warm **Turkish** speech on Discord.
* **Your friend speaks Turkish** on Discord $\rightarrow$ You hear natural **US English** speech in your headphones.
* **Live On-Screen Subtitles & Latency Meter** show both the original phrase and translated output in real time.

---

## ✨ What's New in v3 Turbo

| Feature | Description |
|---|---|
| **⚡ 3-Stage Parallel Turbo Pipeline** | Translates and synthesizes the next sentence while the current sentence is playing, eliminating conversation backlog. |
| **🎙️ Studio Warmth DSP Filter** | Band-limited FFT Sinc resampling + `190 Hz` chest warmth + `7.1 kHz` de-harsh roll-off removes robotic metallic artifacts. |
| **🛡️ 4-Engine Resilient Translator** | Keep-Alive connection pool across 4 translation backends (`GTX`, `Chrome-Dict`, `Lingva`, `MyMemory`) — zero `HTTP 429` rate-limit errors. |
| **⏱️ 3.2s Fast-Failover Voice Guard** | Low-latency neural voices (`Steffan`, `Aria`, `Emel`, `Ahmet`) respond in `~1.5s`, with automatic circuit-breaker failover for `HD` voices. |
| **🌐 Unified Bilingual Interface** | Switch between **English (`US ⇄ TR`)** and **Türkçe (`TR ⇄ US`)** instantly from the top header bar or via `--lang en` / `--lang tr`. |
| **🔊 One-Click Voice Previews** | Audition every outgoing and incoming voice directly in your headphones before joining a Discord channel. |

---

## 🚀 Quick Start (1-Click Auto-Installer for Windows)

No manual Python setup or terminal commands required:

1. **Download:** Download the latest release ZIP from [**Releases**](../../releases) (or click **Code $\rightarrow$ Download ZIP** above) and **Extract All** to a folder.
2. **Run 1-Click Setup:**
   * 🇺🇸 **For English Interface (`US ⇄ TR`):** Double-click **`1_US_Start_Setup.bat`**
   * 🇹🇷 **For Turkish Interface (`TR ⇄ US`):** Double-click **`1_TR_Kurulumu_Baslat.bat`**
   *(If Windows SmartScreen appears, click **More info $\rightarrow$ Run anyway**.)*
3. **Instant Test:** The installer automatically sets up the runtime, creates a **Desktop Shortcut**, and opens the app. Select **Quick Test Mode** or click **🔊 Preview** to test immediately in your headphones!

### For Developers (Manual CLI Setup)

```bash
git clone https://github.com/YOUR_USERNAME/discord-live-voice-translator.git
cd discord-live-voice-translator
pip install -r requirements.txt

# Launch in English mode (You speak EN -> Discord hears TR)
python src/translator_app.pyw --lang en

# Or launch in Turkish mode (You speak TR -> Discord hears EN)
python src/translator_app.pyw --lang tr
```

---

## 🎧 How Audio Routing Works (One-Way vs. Two-Way Mode)

```text
[Outgoing Line]  Your Real Mic ──► v3 Turbo App (Speech -> Translate -> Warm Neural TTS) ──► VB-Cable ──► Discord Mic Input
[Incoming Line]  Discord Speaker Output ──► Hi-Fi Cable ──► v3 Turbo App (Translate -> TTS) ──► Your Real Headphones
```

Choose your mode depending on whether **both** friends or **only one** friend runs the app:

| Scenario | Mode to Select | Free Virtual Cable Needed | Discord Speaker (Output) Setting |
|---|---|---|---|
| **Both friends run the app** *(Recommended)* | **One-Way Discord Mode** | Only [**VB-CABLE**](https://vb-audio.com/Cable/) | Keep your **Real Headphones** |
| **Only ONE person runs the app** | **Two-Way Discord Mode** | [**VB-CABLE**](https://vb-audio.com/Cable/) + [**HI-FI Cable**](https://vb-audio.com/Cable/) | Select **`Hi-Fi Cable Input`** |

> **Driver Installation Note:** After downloading the free ZIP(s) from [vb-audio.com/Cable](https://vb-audio.com/Cable/), extract them, **Right-click** `VBCABLE_Setup_x64.exe` (and `HiFiCableAsioBridgeSetup.exe` if using Two-Way Mode) $\rightarrow$ **Run as administrator** $\rightarrow$ **Install Driver**, then **restart your PC once**.

---

## ⚙️ Discord Voice & Video Configuration

Open **Discord $\rightarrow$ User Settings (Gear Icon) $\rightarrow$ Voice & Video**:

1. **Microphone (Input Device):** Select `VB-Audio Virtual Cable (CABLE Output)`.
2. **Speaker (Output Device):**
   * In **One-Way Mode**: Keep your **Real Headphones**.
   * In **Two-Way Mode**: Select `VB-Audio Hi-Fi Cable (Hi-Fi Cable Input)`.
3. **Input Profile (Critical!):** Select **`Studio`** *(or scroll down and set **Noise Suppression / Krisp** to **None / Off**)*. Otherwise Discord's noise filter may clip synthetic speech!
4. **Input Mode & Sensitivity:** Use **Voice Activity** (not Push-to-Talk), turn **OFF** *"Automatically determine input sensitivity"*, and set the manual slider to **`-70 dB`**.

---

## 📦 Building Standalone Release Packages

Want to generate separate, lightweight end-user ZIP packages (`TR` and `US`) to upload to GitHub Releases? Run:

```bash
python build_releases.py
```

This creates two ready-to-share installers inside `dist/`:
* `dist/Discord_Sesli_Cevirmen_v3_TR_Release.zip`
* `dist/Discord_Voice_Translator_v3_US_Release.zip`

---

## 📄 License

Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for details.
