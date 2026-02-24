# 2xy ColorBot

Ekran merkezindeki piksel rengini sürekli izleyen, hedef renk tespit edildiğinde otomatik olarak tuş/tıklama gönderen yüksek performanslı bir Color Trigger Bot.

> **Platform:** Windows 10/11  
> **Dil:** Python 3.10+  
> **Sürücü:** Interception Driver

---

## Özellikler

- 🎯 Piksel bazlı renk tespiti (MSS ile doğrudan ekran okuma)
- ⚡ Ayarlanabilir gecikme profilleri (Süper Düşük → High)
- 🎨 Mouse ile renk seçimi (canlı picker)
- 🌍 Türkçe / İngilizce dil desteği
- 🔊 Opsiyonel sesli bildirim
- 🐛 Canlı debug log (son 8 olay)
- 💾 Tüm ayarlar `config.json`'a otomatik kaydedilir
- 🏃 Process priority & performance mode ayarı
- 🎮 Interception driver üzerinden gerçekçi input simülasyonu

---

## Gereksinimler

### Sistem
- Windows 10 / 11
- Python 3.10 veya üzeri
- [Interception Driver](https://github.com/oblitum/Interception) kurulu olmalı

### Python Kütüphaneleri
```
mss
keyboard
colorama
interception-python
```

---

## Kurulum

### 1. Interception Driver Kurulumu
```
install-interception.exe /install
```
Kurulum sonrası sistemi **yeniden başlatın**.

### 2. Python Bağımlılıklarını Kur
```bash
pip install -r requirements.txt
```

### 3. Çalıştır
```bash
python main.py
```
> ⚠️ **Yönetici (Admin) olarak çalıştırmanız önerilir.**

---

## Build (EXE Oluşturma)

```bash
build_bot.bat
```

`dist\Spotify.exe` dosyası oluşturulur. EXE şu özelliklere sahiptir:
- Tek dosya (`--onefile`)
- PE metadata: Spotify AB imzalı (kamuflaj)
- Konsol pencere başlığı: `Spotify`

---

## Kullanım

### Hotkey'ler

| Tuş | İşlev |
|-----|-------|
| `F1` | Bot başlat / durdur |
| `F2` | Hedef rengi mouse ile seç |
| `F3` | Tetik tuşunu değiştir (`K` / Sol Tık / Sağ Tık) |
| `F4` | Renk toleransını ayarla (0–50) |
| `F5` | Ses efektleri aç / kapat |
| `F6` | Debug modu aç / kapat |
| `F7` | Fabrika ayarlarına sıfırla |
| `F8` | FOV (tarama alanı) ayarla (1–30 px) |
| `F9` | Input testi |
| `F12` | Gecikme & Performans menüsü |
| `F10` | Çıkış |

### F12 — Gecikme & Performans Menüsü

| Seçenek | Açıklama |
|---------|----------|
| `1` | Süper Düşük Delay (0–5ms) |
| `2` | Low Delay (10–30ms) |
| `3` | Medium Delay (20–50ms) |
| `4` | High Delay (50–100ms) |
| `5` | Performance Mode: Normal → High → Ultra |
| `6` | Process Priority: Normal → High → Realtime |
| `7` | Dil değiştir (TR ↔ EN) |

---

## Ayarlar (`config.json`)

| Ayar | Varsayılan | Açıklama |
|------|-----------|----------|
| `target_rgb` | `[254, 80, 255]` | Hedef piksel rengi |
| `tolerance` | `50` | Renk eşleşme toleransı |
| `fov` | `5` | Tarama alanı (px yarıçapı) |
| `trigger_key` | `k` | Tetik tuşu |
| `delay_min` | `0.0` | Minimum tetikleme gecikmesi (sn) |
| `delay_max` | `0.005` | Maksimum tetikleme gecikmesi (sn) |
| `duration_min` | `0.01` | Minimum tuş basma süresi (sn) |
| `duration_max` | `0.03` | Maksimum tuş basma süresi (sn) |
| `sound_enabled` | `false` | Sesli bildirim |
| `language` | `null` | Dil (ilk açılışta sorulur) |
| `performance_mode` | `normal` | Tarama frekansı (normal/high/ultra) |
| `process_priority` | `high` | Windows process önceliği |

---

## Uyarılar

- `Realtime` process priority sistem donmalarına yol açabilir.
- Interception driver kurulu değilse bot çalışmaz.
- Bazı oyunlar anti-cheat sistemi nedeniyle tespit edebilir; kullanım kullanıcının sorumluluğundadır.

---

## İletişim

**https://solo.to/talhates**
