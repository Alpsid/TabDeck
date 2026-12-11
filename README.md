# ⚡ TabDeck — Eski Tabletini Akıllı PC Kontrol Deck'ine Dönüştür

![Platform](https://img.shields.io/badge/PC-Windows%2010%20%7C%2011-0078D6?style=for-the-badge&logo=windows)
![Android](https://img.shields.io/badge/Tablet-Android%207%2B%20(Android%2010%20Uyumlu)-3DDC84?style=for-the-badge&logo=android)
![Python](https://img.shields.io/badge/Backend-Python%203.10%2B%20%7C%20FastAPI-3776AB?style=for-the-badge&logo=python)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**TabDeck**, kullanılmayan eski Android tabletinizi (veya herhangi bir tablet/telefonu) **Wi-Fi** veya **USB Kablo (ADB)** üzerinden bilgisayarınıza bağlayarak özelleştirilebilir, dokunmatik bir **PC Kontrol Merkezi (Stream Deck alternatifi)** haline getiren açık kaynaklı bir yazılımdır.

---

## ✨ Öne Çıkan Özellikler

### 🎛️ Özelleştirilebilir `8x3` Widget Motoru
* **Tam Dokunmatik Düzenleme Modu:** Parmağınızla widget'ları sürükleyip bırakın, çakışmadan yer değiştirin, yön oklarıyla hizalayın, boyutlarını değiştirin (`1x1`, `2x1`, `1x2`, `2x2`, `3x1`, `4x1`, `4x3`) veya yeni sayfalar oluşturun.
* **PC Tarafında Güvenli Kayıt:** Tüm düzeniniz bilgisayarınızdaki `pc_server/data/user_layout.json` dosyasına kaydedilir.
* **Hazır 3 Sayfalık Varsayılan Menü:**
  1. **Ana Kontrol:** Canlı sistem monitörü, ağ hızı, medya oynatıcı, disk dolulukları, saat, dikey ses sürgüsü ve hızlı sistem butonları.
  2. **Ses Stüdyosu:** Açık uygulamalara göre dinamik ses karıştırıcısı, tam boy ana ses fader'ı, gerçek mikrofon susturma ve ses kısayolları.
  3. **Araçlar & Güç:** Büyük saat & tarih, Pomodoro sayacı, kronometre, sanal masaüstü yönetimi, düzenleme kısayolları ve PC güç kontrolleri.

### 🧩 7 Kategoride 59+ Hazır Widget ve Araç
* **📊 Sistem & Donanım:** CPU, GPU, RAM kullanımı, GPU sıcaklığı, anlık Download/Upload hızı ve disk doluluk barları.
* **⏰ Zaman & Odak:** Dijital saat, saat & tarih, Pomodoro sayacı ve kronometre.
* **🔊 Ses & Medya:** Uygulama bazlı ses karıştırıcı (`pycaw`), dikey ses fader'ı, gerçek Windows mikrofon susturma, medya tuşları, ses %25/%50/%100 ve +/- kontrolleri.
* **🖥️ Masaüstü & Pencere:** Masaüstünü göster, Görev Yöneticisi, ekran alıntısı, sanal masaüstü geçişleri, pencere tam ekran/küçültme, Alt+Tab, pano geçmişi.
* **✂️ Klavye & Düzenleme:** Kopyala, Yapıştır, Kes, Geri Al, Yinele, Kaydet, Bul, Tümünü Seç.
* **⏻ Güç Yönetimi:** PC Kilitle, Sadece Monitörü Kapat, Uyku Modu, Yeniden Başlat, PC Kapat.

### 📱 Sol Dikey Kontrol Barı (Dock)
* **Tüm Uygulamalar Çekmecesi:** Windows 10/11 Başlat Menüsü ve Microsoft Store uygulamalarını (`Get-StartApps`) otomatik tarar, arama yaparak PC'de başlatmanızı sağlar.
* **PC Dosya Gezgini:** Masaüstü, İndirilenler, Belgeler ve tüm sabit disklerde tablet üzerinden gezinip dosyaları bilgisayarda açar.

### 🖥️ Evrensel Donanım & PC Kontrol Merkezi
* **Yönetici İzni Gerektirmez:** NVIDIA (`pynvml`), AMD ve Intel (`Windows PDH / typeperf`) ekran kartlarıyla evrensel uyumludur.
* **Modern PC Kontrol Merkezi (`Tkinter`):** Sunucu başlatma/durdurma, tek tıkla Windows başlangıcına ekleme, Wi-Fi adresi kopyalama, USB (ADB) bağlama ve canlı sistem günlüğü.

### 📲 Özel Android APK (`TabDeck_Android`)
* **Otomatik PC Bulucu (UDP Discovery):** Aynı Wi-Fi ağındaki bilgisayarı IP yazmadan otomatik bulur.
* **Akıllı USB Hata Ayıklama Kontrolü:** USB kablo bağlantısı için Geliştirici Seçenekleri ve USB Hata Ayıklama durumunu kontrol eder, kapalıysa doğrudan ilgili Android ayar ekranına yönlendirir.
* **Gerçek Kiosk Tam Ekran:** Android sistem barlarını gizler, ekranı yatay kilitler ve tabletin uykuya geçmesini engeller.

---

## 📁 Proje Yapısı

```text
TabDeck/
├── TabDeck_Baslat.bat              # Tek tıkla kurulum & PC Kontrol Merkezi başlatıcı
├── requirements.txt                # Python bağımlılıkları
├── .github/workflows/build_apk.yml # GitHub Actions otomatik APK derleyici
├── pc_server/
│   ├── pc_gui.py                   # Masaüstü Kontrol Merkezi arayüzü
│   ├── main.py                     # FastAPI sunucusu, WebSocket hub & UDP keşfi
│   ├── system_stats.py             # CPU, GPU, RAM, Ağ ve Disk izleme
│   ├── audio_controller.py         # Ses karıştırıcı, mikrofon & medya kontrolü
│   └── tools.py                    # Uygulama tarayıcı, dosya gezgini & aksiyonlar
├── tablet_ui/                      # Responsive 8x3 widget arayüzü (HTML/CSS/JS)
└── TabDeck_Android/                # Android Studio ile derlenebilir Native APK projesi
