"""
app.py
------
Streamlit tabanlı interaktif dashboard.

Çalıştırmak için:
    streamlit run app.py

Kullanıcı soldan parametreleri seçer,
"Simülasyonu Çalıştır" butonuna basar ve sonuçları görür.
"""

import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd

from simulation import CallCenterSimulation
from utils import (
    results_to_dataframe,
    plot_queue_over_time,
    plot_call_outcomes,
    plot_agent_utilization,
    plot_avg_wait_comparison,
    plot_abandon_rate_comparison,
    build_summary_table,
)

# =============================================================================
# Sayfa Ayarları
# =============================================================================
st.set_page_config(
    page_title="Çağrı Merkezi Simülasyonu",
    layout="wide",
)

st.title("Çağrı Merkezi Bekleme Simülasyonu")
st.markdown(
    "Bu uygulama, SimPy tabanlı olay-güdümlü simülasyon kullanarak bir çağrı merkezini modellemektedir. "
    "Soldaki panelden parametreleri değiştirip simülasyonu çalıştırabilirsiniz."
)

# =============================================================================
# Sol Panel — Parametreler
# =============================================================================
st.sidebar.header("Simülasyon Parametreleri")

num_agents = st.sidebar.slider(
    "Temsilci Sayısı", min_value=1, max_value=10, value=3, step=1
)

sim_duration = st.sidebar.slider(
    "Simülasyon Süresi (dakika)", min_value=60, max_value=1440, value=480, step=30
)

avg_arrival = st.sidebar.slider(
    "Ort. Çağrı Geliş Aralığı (dakika)", min_value=0.5, max_value=10.0, value=3.0, step=0.5
)

avg_service = st.sidebar.slider(
    "Ort. Görüşme Süresi (dakika)", min_value=1.0, max_value=20.0, value=5.0, step=0.5
)

max_wait = st.sidebar.slider(
    "Maks. Bekleme Süresi (dakika)", min_value=1.0, max_value=15.0, value=5.0, step=0.5
)

seed = st.sidebar.number_input("Seed (Rastgelelik Kontrolü)", min_value=0, max_value=9999, value=42)

st.sidebar.markdown("---")
st.sidebar.subheader("Senaryo Karşılaştırması")
compare_scenarios = st.sidebar.multiselect(
    "Karşılaştırılacak Temsilci Sayıları",
    options=[1, 2, 3, 4, 5, 6, 7, 8],
    default=[2, 3, 5],
)

run_button = st.sidebar.button("Simülasyonu Çalıştır", type="primary")

# =============================================================================
# Simülasyon Çalıştırma
# =============================================================================
if run_button:
    # --- Tekli Simülasyon ---
    with st.spinner(f"{num_agents} temsilciyle simülasyon çalışıyor..."):
        sim = CallCenterSimulation(
            num_agents=num_agents,
            sim_duration=sim_duration,
            avg_arrival_interval=avg_arrival,
            avg_service_time=avg_service,
            max_wait_time=max_wait,
            seed=int(seed),
        )
        sim.run()
        metrics = sim.get_metrics()

    # --- Metrik Kartları ---
    st.subheader(f"Simülasyon Sonuçları ({num_agents} Temsilci)")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Toplam Çağrı", metrics["total_arrivals"])
    col2.metric("Cevaplanan", metrics["total_served"], f"%{metrics['service_rate']}")
    col3.metric("Terk Eden", metrics["total_abandoned"], f"-%{metrics['abandon_rate']}", delta_color="inverse")
    col4.metric("Temsilci Kullanımı", f"%{metrics['agent_utilization_pct']}")

    col5, col6, col7 = st.columns(3)
    col5.metric("Ort. Bekleme Süresi", f"{metrics['avg_wait_all_min']} dk")
    col6.metric("Max. Bekleme Süresi", f"{metrics['max_wait_min']} dk")
    col7.metric("Ort. Kuyruk Uzunluğu", f"{metrics['avg_queue_length']} kişi")

    # --- Kuyruk Grafiği ---
    st.subheader("Kuyruk Uzunluğu Zaman Grafiği")
    fig, ax = plt.subplots(figsize=(10, 3))
    plot_queue_over_time(sim, ax=ax)
    st.pyplot(fig)
    plt.close(fig)

    # --- Müşteri Detay Tablosu ---
    st.subheader("Müşteri Detay Tablosu (İlk 50 Kayıt)")
    df = results_to_dataframe(sim)
    # Sütun adlarını Türkçeleştir
    df.columns = ["Müşteri No", "Geliş Zamanı (dk)", "Bekleme (dk)", "Görüşme (dk)", "Durum"]
    st.dataframe(df.head(50), use_container_width=True)

    # --- Senaryo Karşılaştırması ---
    if compare_scenarios:
        st.markdown("---")
        st.subheader("Senaryo Karşılaştırması")

        with st.spinner("Tüm senaryolar çalışıyor..."):
            metrics_list = []
            for n in sorted(compare_scenarios):
                s = CallCenterSimulation(
                    num_agents=n,
                    sim_duration=sim_duration,
                    avg_arrival_interval=avg_arrival,
                    avg_service_time=avg_service,
                    max_wait_time=max_wait,
                    seed=int(seed),
                )
                s.run()
                metrics_list.append(s.get_metrics())

        # Özet Tablo
        summary = build_summary_table(metrics_list)
        st.dataframe(summary, use_container_width=True)

        # Karşılaştırma Grafikleri — 2 sütunlu düzen
        col_a, col_b = st.columns(2)

        with col_a:
            fig2, ax2 = plt.subplots(figsize=(6, 4))
            plot_call_outcomes(metrics_list, ax=ax2)
            st.pyplot(fig2)
            plt.close(fig2)

            fig4, ax4 = plt.subplots(figsize=(6, 4))
            plot_avg_wait_comparison(metrics_list, ax=ax4)
            st.pyplot(fig4)
            plt.close(fig4)

        with col_b:
            fig3, ax3 = plt.subplots(figsize=(6, 4))
            plot_agent_utilization(metrics_list, ax=ax3)
            st.pyplot(fig3)
            plt.close(fig3)

            fig5, ax5 = plt.subplots(figsize=(6, 4))
            plot_abandon_rate_comparison(metrics_list, ax=ax5)
            st.pyplot(fig5)
            plt.close(fig5)

else:
    st.info("Soldaki panelden parametreleri ayarlayıp 'Simülasyonu Çalıştır' butonuna tıklayın.")
