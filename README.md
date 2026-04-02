# 📞 Çağrı Merkezi Bekleme Simülasyonu

> **Benzetim Programları Dersi — Vize Projesi**  
> Öğrenci: Mehmet Furkan GÜNEŞ — 22430070005

---

## 📌 Proje Hakkında

Bu proje, bir çağrı merkezindeki kuyruk dinamiklerini **SimPy** kütüphanesi ile olay-güdümlü (event-driven) simülasyon yöntemiyle modellemektedir.

### Modellenen Davranışlar
- Müşteriler rastgele aralıklarla sisteme arama yapar (üstel dağılım).
- Boş temsilci varsa çağrı hemen karşılanır.
- Boş temsilci yoksa müşteri kuyruğa alınır.
- Maksimum bekleme süresini aşan müşteri çağrıyı terk eder.
- Her çağrının rastgele bir görüşme süresi vardır.

---

## 📁 Dosya Yapısı

```
call_center_simulation/
│
├── simulation.py   → Simülasyon motoru (SimPy tabanlı)
├── utils.py        → Grafik ve DataFrame araçları
├── main.py         → Senaryo analizi ve grafik çıktıları
├── app.py          → Streamlit interaktif dashboard
├── requirements.txt
└── README.md
```

---

## ⚙️ Kurulum

### 1. Bağımlılıkları Yükle

```bash
pip install -r requirements.txt
```

### 2. Terminal Simülasyonu (Grafikler + Tablo)

```bash
python main.py
```

### 3. Streamlit Dashboard

```bash
streamlit run app.py
```

---

## 📊 Simülasyon Parametreleri (main.py içinde değiştirilebilir)

| Parametre | Varsayılan Değer | Açıklama |
|---|---|---|
| `SIM_DURATION` | 480 dk | 8 saatlik iş günü |
| `AVG_ARRIVAL_INTERVAL` | 3.0 dk | Ortalama çağrı geliş aralığı |
| `AVG_SERVICE_TIME` | 5.0 dk | Ortalama görüşme süresi |
| `MAX_WAIT_TIME` | 5.0 dk | Müşteri tolerans süresi |
| `SEED` | 42 | Rastgelelik seed |
| `SCENARIOS` | [2, 3, 5] | Test edilecek temsilci sayıları |

---

## 📈 Üretilen Çıktılar

### Metrikler
- Toplam gelen / cevaplanan / terk eden çağrı sayısı
- Cevap ve terk oranları (%)
- Ortalama ve maksimum bekleme süreleri
- Temsilci kullanım oranı (%)
- Ortalama kuyruk uzunluğu

### Grafikler
1. `queue_2_agents.png` — Kuyruk uzunluğu zaman grafiği (2 temsilci)
2. `queue_3_agents.png` — Kuyruk uzunluğu zaman grafiği (3 temsilci)
3. `queue_5_agents.png` — Kuyruk uzunluğu zaman grafiği (5 temsilci)
4. `scenario_comparison.png` — 4 panelli karşılaştırma grafiği

---

## 🧪 Senaryolar

| Senaryo | Temsilci Sayısı |
|---|---|
| Az kaynak | 2 |
| Orta düzey | 3 |
| Yeterli kaynak | 5 |

---

## 🛠️ Kullanılan Teknolojiler

- **Python 3.9+**
- **SimPy** — Olay-güdümlü simülasyon
- **Pandas** — Veri analizi
- **Matplotlib** — Grafik çizimi
- **NumPy** — Sayısal işlemler
- **Streamlit** — Dashboard arayüzü

---

## 📝 Örnek Terminal Çıktısı

```
==================================================
  Senaryo: 3 Temsilci
==================================================
  Toplam Gelen Çağrı      : 157
  Cevaplanan Çağrı        : 141
  Terk Eden Müşteri       : 16
  Cevap Oranı             : %89.8
  Terk Oranı              : %10.2
  Ort. Bekleme Süresi     : 1.43 dk
  Max. Bekleme Süresi     : 5.0 dk
  Temsilci Kullanım Oranı : %87.3
  Ort. Kuyruk Uzunluğu    : 0.72 kişi
```
