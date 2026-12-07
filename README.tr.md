<p align="center">
  <img src="docs/assets/banner.svg" alt="Discord Canlı Sesli Çevirmen v3 Turbo" width="100%"/>
</p>

<p align="center">
  <a href="README.tr.md"><img src="https://img.shields.io/badge/Dil-T%C3%BCrk%C3%A7e_(TR)-23a55a?style=for-the-badge" alt="Türkçe"/></a>
  <a href="README.md"><img src="https://img.shields.io/badge/Language-English_(US)-5865F2?style=for-the-badge" alt="English"/></a>
  <img src="https://img.shields.io/badge/Platform-Windows_10%2F11-0078D6?style=for-the-badge&logo=windows" alt="Windows"/>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/Lisans-MIT-f0b232?style=for-the-badge" alt="MIT Lisansı"/>
</p>

> 🇹🇷 **Türkçe dokümantasyonu görüntülüyorsunuz.** | 🇺🇸 [**Click here for English Documentation (`README.md`)**](README.md)

**Discord Canlı Sesli Çevirmen v3 Turbo**, Discord sesli sohbet odalarında **Türkçe** ve **Amerikan İngilizcesi** konuşan iki kişinin hiçbir süre veya kota sınırı olmadan gerçek zamanlı konuşmasını sağlayan açık kaynaklı bir masaüstü ses köprüsüdür:

* **Siz Türkçe konuşursunuz** $\rightarrow$ Karşı tarafa Discord üzerinden doğal ve sıcak **Amerikan İngilizcesi** ses gider.
* **Arkadaşınız İngilizce konuşur** $\rightarrow$ Kulaklığınıza anında doğal **Türkçe** ses gelir.
* **Canlı Altyazı ve Gecikme Ölçer** ile söylenen ve çevrilen tüm cümleler saniyesiyle ekranda akar.

---

## ✨ v3 Turbo Sürümündeki Yenilikler

| Özellik | Açıklama |
|---|---|
| **⚡ 3 Aşamalı Paralel Turbo Motor** | Bir cümle seslendirilirken arkadan gelen yeni cümle bekletilmeden paralel çevrilir; konuşmalarda yığılma olmaz. |
| **🎙️ Stüdyo Sıcak Ses Filtresi (DSP)** | Kayıpsız FFT Sinc örnekleme + `190 Hz` göğüs sıcaklığı + `7.1 kHz` sert tiz yumuşatma ile metalik/robotik tınıyı ortadan kaldırır. |
| **🛡️ 4 Yedekli Kesintisiz Çeviri** | Kalıcı `Keep-Alive` bağlantılı 4 ayrı çeviri motoru sayesinde `TooManyRequests (HTTP 429)` sunucu engeline takılmaz. |
| **⏱️ 3.2 sn Akıllı Zaman Aşımı Koruması** | Hızlı doğal sesler (`Steffan`, `Aria`, `Emel`, `Ahmet`) `~1.5 sn` içinde yanıt verir; yavaş sunucularda otomatik hızlı yedek devreye girer. |
| **🌐 Tek Çekirdekte Çift Dil (`TR ⇄ EN`)** | Üst bardaki dil butonuyla veya kurulum kısayoluyla tek tıkla **Türkçe (`TR ⇄ US`)** ve **İngilizce (`US ⇄ TR`)** modları arasında geçiş yapar. |
| **🔊 Tek Tıkla Ses Önizleme** | Odaya girmeden önce **🔊 Dinle** butonlarıyla tüm ses modellerini kulaklığınızdan anında test edebilirsiniz. |

---

## 🚀 Tek Tıkla Hızlı Kurulum (Son Kullanıcılar İçin)

Komut satırı veya manuel Python kurulumu gerektirmez:

1. **İndirin:** Sağ taraftaki [**Releases (Sürümler)**](../../releases) bölümünden hazır kurulum ZIP paketini (veya yukarıdan **Code $\rightarrow$ Download ZIP**) indirin ve sağ tıklayıp **Klasöre Çıkart (Tümünü Ayıkla)** deyin.
2. **Kurulumu Başlatın:**
   * 🇹🇷 **Türkçe Arayüz ve `TR ⇄ US` Yönü İçin:** **`1_TR_Kurulumu_Baslat.bat`** dosyasına çift tıklayın.
   * 🇺🇸 **Amerikalı Arkadaşınız (`US ⇄ TR`) İçin:** **`1_US_Start_Setup.bat`** dosyasına çift tıklayın.
   *(Windows SmartScreen uyarısı çıkarsa **Ek bilgi $\rightarrow$ Yine de çalıştır** seçeneğine tıklayın.)*
3. **Hemen Deneyin:** Kurulum sihirbazı gerekli tüm ses altyapısını otomatik kurar, **Masaüstünüze uygulama kısayolunu ekler** ve programı açar. **🔊 Dinle** butonuna basarak veya **Hızlı Deneme Modu** ile hemen test edebilirsiniz!

### Geliştiriciler İçin Kurulum (Terminal)

```bash
git clone https://github.com/KULLANICI_ADINIZ/discord-live-voice-translator.git
cd discord-live-voice-translator
pip install -r requirements.txt

# Türkçe arayüz ile başlat (Sen TR konuşursun -> Discord'a US gider)
python src/translator_app.pyw --lang tr

# İngilizce arayüz ile başlat (Sen US konuşursun -> Discord'a TR gider)
python src/translator_app.pyw --lang en
```

---

## 🎧 Hangi Modu Seçmeliyim? (Tek Yönlü vs. Çift Yönlü)

```text
[Giden Hat]  Gerçek Mikrofonun ──► v3 Turbo Çevirmen (TR -> US) ──► VB-Cable ──► Discord Mikrofon Girişi
[Gelen Hat]  Discord Hoparlör Çıkışı ──► Hi-Fi Cable ──► v3 Turbo Çevirmen (US -> TR) ──► Gerçek Kulaklığın
```

| Kullanım Senaryosu | Seçilecek Mod | Gerekli Ücretsiz Sanal Kablo | Discord Hoparlör (Çıkış) Ayarı |
|---|---|---|---|
| **Sadece SENDE program kuruluysa** *(Arkadaşın normal Discord kullanır)* | **Çift Yönlü Discord** | [**VB-CABLE**](https://vb-audio.com/Cable/) + [**HI-FI Cable**](https://vb-audio.com/Cable/) | **`Hi-Fi Cable Input`** seçilir |
| **İKİNİZDE DE program kuruluysa** *(En düşük gecikme)* | **Tek Yönlü Discord** | Sadece [**VB-CABLE**](https://vb-audio.com/Cable/) | Kendi **Gerçek Kulaklığın** kalır |

> **Sanal Kablo Kurulum Notu:** [vb-audio.com/Cable](https://vb-audio.com/Cable/) sayfasından indirdiğiniz ZIP dosyalarını klasöre çıkartın, `VBCABLE_Setup_x64.exe` (ve Çift Yönlü kullanacaksanız `HiFiCableAsioBridgeSetup.exe`) dosyasına **Sağ Tık $\rightarrow$ Yönetici Olarak Çalıştır** diyerek **Install Driver** butonuna basın ve bilgisayarınızı **1 kez yeniden başlatın**. *(Yeniden başlatma sonrası Windows varsayılan hoparlörü değişirse sağ alttaki ses simgesinden tekrar kendi gerçek kulaklığınızı seçin.)*

---

## ⚙️ Discord Ses ve Görüntü Ayarları

**Discord $\rightarrow$ Kullanıcı Ayarları (Çark Simgesi) $\rightarrow$ Ses ve Görüntü** menüsünde şu 4 adımı uygulayın:

1. **Mikrofon (Giriş Aygıtı):** `VB-Audio Virtual Cable (CABLE Output)` seçin.
2. **Hoparlör (Çıkış Aygıtı):**
   * **Çift Yönlü Modda:** `VB-Audio Hi-Fi Cable (Hi-Fi Cable Input)` seçin.
   * **Tek Yönlü Modda:** Kendi gerçek **Kulaklığınız** seçili kalsın.
3. **Giriş Profili (Çok Önemli!):** **`Stüdyo`** seçeneğini işaretleyin *(veya aşağı inip **Gürültü Azaltma / Krisp** özelliğini **Hiçbiri / Kapalı** yapın)*. Açık kalırsa Discord çeviri sesini gürültü sanıp kesebilir.
4. **Giriş Modu ve Duyarlılık:** Giriş modunu **Ses Etkinliği** yapın (Bas-Konuş kullanmayın), *"Giriş duyarlılığını otomatik olarak belirle"* ayarını **kapatın** ve çubuğu **`-70 dB`** civarına çekin.

---

## 📦 GitHub Releases İçin Ayrı TR / US Paketleri Üretme

Kodda bir güncelleme yaptığınızda son kullanıcılar için tek komutla hem Türkçe hem İngilizce hazır kurulum ZIP paketleri oluşturmak için:

```bash
python build_releases.py
```

Bu komut `dist/` klasörü altında iki ayrı hazır paket üretir:
* `dist/Discord_Sesli_Cevirmen_v3_TR_Release.zip`
* `dist/Discord_Voice_Translator_v3_US_Release.zip`

---

## 📄 Lisans

Bu proje **MIT Lisansı** altında açık kaynak olarak sunulmuştur. Detaylar için [`LICENSE`](LICENSE) dosyasına göz atabilirsiniz.
