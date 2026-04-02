"""
main.py
-------
Simülasyonu çalıştıran ve grafikleri üreten ana dosya.

Çalıştırmak için:
    python main.py

Senaryo analizi:
    - 2 temsilci
    - 3 temsilci
    - 5 temsilci
"""

import matplotlib.pyplot as plt
import pandas as pd

from simulation import CallCenterSimulation
from utils import (
    results_to_dataframe,
    queue_log_to_dataframe,
    plot_queue_over_time,
    plot_call_outcomes,
    plot_agent_utilization,
    plot_avg_wait_comparison,
    plot_abandon_rate_comparison,
    build_summary_table,
)

# =============================================================================
# ORTAK PARAMETRELEDosyar (kolayca değiştirilebilir)
# =============================================================================
SIM_DURATION          = 480   # dakika (8 saatlik iş günü)
AVG_ARRIVAL_INTERVAL  = 3.0   # dakika — ortalama çağrı geliş aralığı
AVG_SERVICE_TIME      = 5.0   # dakika — ortalama görüşme süresi
MAX_WAIT_TIME         = 5.0   # dakika — müşterinin dayanabileceği maksimum bekleme
SEED                  = 42    # tekrar üretilebilirlik için sabit seed

# Karşılaştırılacak senaryolar: farklı temsilci sayıları
SCENARIOS = [2, 3, 5]


def run_scenario(num_agents: int) -> CallCenterSimulation:
    """
    Verilen temsilci sayısıyla bir simülasyon çalıştırır ve nesneyi döndürür.
    """
    print(f"\n{'='*50}")
    print(f"  Senaryo: {num_agents} Temsilci")
    print(f"{'='*50}")

    sim = CallCenterSimulation(
        num_agents=num_agents,
        sim_duration=SIM_DURATION,
        avg_arrival_interval=AVG_ARRIVAL_INTERVAL,
        avg_service_time=AVG_SERVICE_TIME,
        max_wait_time=MAX_WAIT_TIME,
        seed=SEED,
    )
    sim.run()
    return sim


def print_metrics(metrics: dict):
    """
    Metrikleri terminale düzgün biçimde yazdırır.
    """
    print(f"  Toplam Gelen Çağrı      : {metrics['total_arrivals']}")
    print(f"  Cevaplanan Çağrı        : {metrics['total_served']}")
    print(f"  Terk Eden Müşteri       : {metrics['total_abandoned']}")
    print(f"  Cevap Oranı             : %{metrics['service_rate']}")
    print(f"  Terk Oranı              : %{metrics['abandon_rate']}")
    print(f"  Ort. Bekleme Süresi     : {metrics['avg_wait_all_min']} dk")
    print(f"  Max. Bekleme Süresi     : {metrics['max_wait_min']} dk")
    print(f"  Temsilci Kullanım Oranı : %{metrics['agent_utilization_pct']}")
    print(f"  Ort. Kuyruk Uzunluğu    : {metrics['avg_queue_length']} kişi")


def main():
    # ------------------------------------------------------------------
    # 1. Tüm senaryoları çalıştır
    # ------------------------------------------------------------------
    simulations = []
    metrics_list = []

    for n in SCENARIOS:
        sim = run_scenario(n)
        m = sim.get_metrics()
        simulations.append(sim)
        metrics_list.append(m)
        print_metrics(m)

    # ------------------------------------------------------------------
    # 2. Özet tablo (pandas DataFrame)
    # ------------------------------------------------------------------
    print("\n" + "="*60)
    print("  SENARYO KARŞILAŞTIRMA TABLOSU")
    print("="*60)
    summary_df = build_summary_table(metrics_list)
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 120)
    print(summary_df.to_string(index=False))

    # ------------------------------------------------------------------
    # 3. Her senaryonun detaylı müşteri verisi (ilk 10 satır)
    # ------------------------------------------------------------------
    for sim in simulations:
        df = results_to_dataframe(sim)
        print(f"\n--- {sim.num_agents} Temsilci — İlk 10 Müşteri Kaydı ---")
        print(df.head(10).to_string(index=False))

    # ------------------------------------------------------------------
    # 4. Grafik 1: Her senaryo için kuyruk uzunluğu — ayrı figürler
    # ------------------------------------------------------------------
    for sim in simulations:
        fig, ax = plt.subplots(figsize=(10, 4))
        plot_queue_over_time(sim, ax=ax)
        plt.tight_layout()
        fname = f"queue_{sim.num_agents}_agents.png"
        plt.savefig(fname, dpi=150)
        print(f"\nGrafik kaydedildi: {fname}")
        plt.show()

    # ------------------------------------------------------------------
    # 5. Karşılaştırmalı grafikler (Grafik 2-5) — tek figür, 2x2 grid
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Çağrı Merkezi Simülasyonu — Senaryo Karşılaştırması", fontsize=15, fontweight="bold")

    plot_call_outcomes(metrics_list, ax=axes[0, 0])
    plot_agent_utilization(metrics_list, ax=axes[0, 1])
    plot_avg_wait_comparison(metrics_list, ax=axes[1, 0])
    plot_abandon_rate_comparison(metrics_list, ax=axes[1, 1])

    plt.tight_layout()
    plt.savefig("scenario_comparison.png", dpi=150)
    print("\nKarşılaştırma grafiği kaydedildi: scenario_comparison.png")
    plt.show()

    print("\nSimülasyon tamamlandı!")


if __name__ == "__main__":
    main()
