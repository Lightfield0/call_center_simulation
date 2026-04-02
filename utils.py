"""
utils.py
--------
Yardımcı fonksiyonlar:
- Simülasyon sonuçlarını pandas DataFrame'e çevirme
- Grafik oluşturma (matplotlib)
- Senaryo karşılaştırma tablosu
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd
import numpy as np


# =============================================================================
# 1. SONUÇLARI DATAFRAME'E ÇEVİR
# =============================================================================

def results_to_dataframe(simulation) -> pd.DataFrame:
    """
    Simülasyon nesnesinin results listesini pandas DataFrame olarak döndürür.
    Her satır bir müşteriyi temsil eder.
    """
    return pd.DataFrame(simulation.results)


def queue_log_to_dataframe(simulation) -> pd.DataFrame:
    """
    Kuyruk uzunluğu zaman serisini DataFrame olarak döndürür.
    """
    df = pd.DataFrame(simulation.queue_log, columns=["time", "queue_length"])
    return df


# =============================================================================
# 2. GRAFİKLER
# =============================================================================

def plot_queue_over_time(simulation, ax=None, save_path: str = None):
    """
    Zaman içinde kuyruk uzunluğu grafiği.
    Grafik 1: Queue Length vs Time
    """
    df = queue_log_to_dataframe(simulation)

    if ax is None:
        fig, ax = plt.subplots(figsize=(10, 4))
    else:
        fig = ax.figure

    ax.plot(df["time"], df["queue_length"], color="#2196F3", linewidth=1.5, alpha=0.8)
    ax.fill_between(df["time"], df["queue_length"], alpha=0.2, color="#2196F3")
    ax.set_title(f"Kuyruk Uzunluğu Zaman Grafiği ({simulation.num_agents} Temsilci)", fontsize=13)
    ax.set_xlabel("Zaman (dakika)")
    ax.set_ylabel("Kuyruktaki Kişi Sayısı")
    ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    ax.grid(True, alpha=0.3)

    if save_path:
        fig.tight_layout()
        fig.savefig(save_path, dpi=150)
    return ax


def plot_call_outcomes(metrics_list: list, ax=None, save_path: str = None):
    """
    Her senaryo için cevaplanan ve terk edilen çağrı sayısı bar grafiği.
    Grafik 2: Call Outcomes Comparison
    """
    labels = [f"{m['num_agents']} Temsilci" for m in metrics_list]
    served = [m["total_served"] for m in metrics_list]
    abandoned = [m["total_abandoned"] for m in metrics_list]

    x = np.arange(len(labels))
    width = 0.35

    if ax is None:
        fig, ax = plt.subplots(figsize=(8, 5))
    else:
        fig = ax.figure

    bars1 = ax.bar(x - width / 2, served, width, label="Cevaplanan", color="#4CAF50")
    bars2 = ax.bar(x + width / 2, abandoned, width, label="Terk Eden", color="#F44336")

    ax.set_title("Senaryo Karşılaştırması: Cevaplanan ve Terk Eden Çağrılar", fontsize=13)
    ax.set_xlabel("Senaryo")
    ax.set_ylabel("Çağrı Sayısı")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend()
    ax.grid(True, axis="y", alpha=0.3)

    # Değerleri barların üstüne yaz
    for bar in bars1:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                str(int(bar.get_height())), ha="center", va="bottom", fontsize=9)
    for bar in bars2:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                str(int(bar.get_height())), ha="center", va="bottom", fontsize=9)

    if save_path:
        fig.tight_layout()
        fig.savefig(save_path, dpi=150)
    return ax


def plot_agent_utilization(metrics_list: list, ax=None, save_path: str = None):
    """
    Temsilci kullanım oranı (utilization) grafiği.
    Grafik 3: Agent Utilization
    """
    labels = [f"{m['num_agents']} Temsilci" for m in metrics_list]
    utilization = [m["agent_utilization_pct"] for m in metrics_list]

    if ax is None:
        fig, ax = plt.subplots(figsize=(7, 5))
    else:
        fig = ax.figure

    colors = ["#FF9800" if u > 80 else "#8BC34A" for u in utilization]
    bars = ax.bar(labels, utilization, color=colors)

    ax.axhline(y=80, color="red", linestyle="--", alpha=0.7, label="Yüksek Yük Eşiği (%80)")
    ax.set_title("Temsilci Kullanım Oranı (%)", fontsize=13)
    ax.set_xlabel("Senaryo")
    ax.set_ylabel("Kullanım Oranı (%)")
    ax.set_ylim(0, 110)
    ax.legend()
    ax.grid(True, axis="y", alpha=0.3)

    for bar, val in zip(bars, utilization):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                f"%{val}", ha="center", va="bottom", fontsize=10, fontweight="bold")

    if save_path:
        fig.tight_layout()
        fig.savefig(save_path, dpi=150)
    return ax


def plot_avg_wait_comparison(metrics_list: list, ax=None, save_path: str = None):
    """
    Farklı temsilci sayıları için ortalama bekleme süresi karşılaştırması.
    Grafik 4: Average Wait Time
    """
    labels = [f"{m['num_agents']} Temsilci" for m in metrics_list]
    avg_waits = [m["avg_wait_all_min"] for m in metrics_list]

    if ax is None:
        fig, ax = plt.subplots(figsize=(7, 5))
    else:
        fig = ax.figure

    ax.plot(labels, avg_waits, marker="o", linewidth=2, color="#9C27B0",
            markersize=10, markerfacecolor="white", markeredgewidth=2)

    for i, (label, val) in enumerate(zip(labels, avg_waits)):
        ax.annotate(f"{val:.2f} dk",
                    xy=(i, val),
                    xytext=(0, 15),
                    textcoords="offset points",
                    ha="center",
                    fontsize=9)

    ax.set_title("Ortalama Bekleme Süresi Karşılaştırması", fontsize=13)
    ax.set_xlabel("Senaryo")
    ax.set_ylabel("Ortalama Bekleme Süresi (dakika)")
    ax.grid(True, alpha=0.3)
    ax.set_ylim(bottom=0)

    if save_path:
        fig.tight_layout()
        fig.savefig(save_path, dpi=150)
    return ax


def plot_abandon_rate_comparison(metrics_list: list, ax=None, save_path: str = None):
    """
    Farklı temsilci sayıları için çağrı kayıp oranı karşılaştırması.
    Grafik 5: Abandon Rate
    """
    labels = [f"{m['num_agents']} Temsilci" for m in metrics_list]
    rates = [m["abandon_rate"] for m in metrics_list]

    if ax is None:
        fig, ax = plt.subplots(figsize=(7, 5))
    else:
        fig = ax.figure

    colors = plt.cm.RdYlGn_r(np.linspace(0.2, 0.8, len(rates)))
    bars = ax.bar(labels, rates, color=colors)

    ax.set_title("Çağrı Kayıp (Terk) Oranı Karşılaştırması (%)", fontsize=13)
    ax.set_xlabel("Senaryo")
    ax.set_ylabel("Terk Oranı (%)")
    ax.set_ylim(0, 100)
    ax.grid(True, axis="y", alpha=0.3)

    for bar, val in zip(bars, rates):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                f"%{val}", ha="center", va="bottom", fontsize=10, fontweight="bold")

    if save_path:
        fig.tight_layout()
        fig.savefig(save_path, dpi=150)
    return ax


# =============================================================================
# 3. ÖZET TABLO
# =============================================================================

def build_summary_table(metrics_list: list) -> pd.DataFrame:
    """
    Tüm senaryoların metriklerini bir pandas DataFrame olarak döndürür.
    Raporda kullanmak için idealdir.
    """
    rows = []
    for m in metrics_list:
        rows.append({
            "Temsilci Sayısı": m["num_agents"],
            "Toplam Çağrı": m["total_arrivals"],
            "Cevaplanan": m["total_served"],
            "Terk Eden": m["total_abandoned"],
            "Cevap Oranı (%)": m["service_rate"],
            "Terk Oranı (%)": m["abandon_rate"],
            "Ort. Bekleme (dk)": m["avg_wait_all_min"],
            "Max. Bekleme (dk)": m["max_wait_min"],
            "Temsilci Kullanımı (%)": m["agent_utilization_pct"],
            "Ort. Kuyruk Uzunluğu": m["avg_queue_length"],
        })
    return pd.DataFrame(rows)
