"""
simulation.py
-------------
Çağrı merkezi simülasyonunun çekirdeği.
SimPy kütüphanesi kullanılarak olay-tabanlı (event-driven) simülasyon yapılır.

Temel Kavramlar:
- Müşteri (customer): belli aralıklarla sisteme giren varlık
- Temsilci (agent): sınırlı sayıda kaynak; müşterilere hizmet verir
- Kuyruk (queue): boş temsilci yoksa müşteriler burada bekler
- Terk (abandon): maksimum bekleme süresi aşılırsa müşteri kuyruğu terk eder
"""

import simpy
import random
import numpy as np


class CallCenterSimulation:
    """
    Çağrı merkezi simülasyon sınıfı.
    Tüm parametreler kurucu (constructor) üzerinden alınır.
    """

    def __init__(
        self,
        num_agents: int = 3,
        sim_duration: int = 480,
        avg_arrival_interval: float = 3.0,
        avg_service_time: float = 5.0,
        max_wait_time: float = 5.0,
        seed: int = 42,
    ):
        """
        Parametreler:
        - num_agents          : Temsilci sayısı
        - sim_duration        : Simülasyon süresi (dakika)
        - avg_arrival_interval: Ortalama çağrı geliş aralığı (dakika)
        - avg_service_time    : Ortalama görüşme süresi (dakika)
        - max_wait_time       : Müşterinin kuyruğa girmeden önce bekleyeceği maksimum süre (dakika)
        - seed                : Rastgelelik için seed
        """
        self.num_agents = num_agents
        self.sim_duration = sim_duration
        self.avg_arrival_interval = avg_arrival_interval
        self.avg_service_time = avg_service_time
        self.max_wait_time = max_wait_time
        self.seed = seed

        # Sonuç takip listeleri
        self.results = []          # Her müşterinin verisi
        self.queue_log = []        # (zaman, kuyruk_uzunluğu) çiftleri

        # İstatistik sayaçları
        self.total_arrivals = 0
        self.total_served = 0
        self.total_abandoned = 0

    def run(self):
        """
        Simülasyonu başlatır ve bitene kadar çalıştırır.
        Simülasyon bittikten sonra results listesi dolu olur.
        """
        # SimPy ortamı oluştur
        self.env = simpy.Environment()
        random.seed(self.seed)
        np.random.seed(self.seed)

        # Temsilcileri SimPy kaynağı olarak tanımla (Resource)
        # capacity = temsilci sayısı
        self.agents = simpy.Resource(self.env, capacity=self.num_agents)

        # Müşteri üretici süreci başlat
        self.env.process(self._customer_generator())

        # Simülasyonu çalıştır
        self.env.run(until=self.sim_duration)

    def _customer_generator(self):
        """
        Simülasyon boyunca müşterileri sisteme sokar.
        Müşteriler arasındaki süre üstel dağılımdan (exponential) alınır.
        """
        customer_id = 0
        while True:
            # Bir sonraki müşterinin gelmesine kadar bekle
            inter_arrival = random.expovariate(1.0 / self.avg_arrival_interval)
            yield self.env.timeout(inter_arrival)

            customer_id += 1
            self.total_arrivals += 1

            # Her müşteri için ayrı bir süreç başlat
            self.env.process(self._customer_process(customer_id))

    def _customer_process(self, customer_id: int):
        """
        Tek bir müşterinin simülasyon içindeki yaşam döngüsü:
        1. Sisteme gir
        2. Boş temsilci bekle (ya da terk et)
        3. Hizmet al
        4. Ayrıl
        """
        arrival_time = self.env.now          # müşteri sisteme girdi
        waited = 0.0                          # kaç dakika bekledi
        served = False                        # hizmet aldı mı?

        # Temsilci isteğini oluştur (kuyruğa gir ya da hemen al)
        with self.agents.request() as req:

            # Kuyruk uzunluğunu kaydet (müşteri gelmeden önce)
            queue_size = len(self.agents.queue)
            self.queue_log.append((arrival_time, queue_size))

            # Maksimum bekleme süresiyle birlikte temsilci bekle
            # simpy.AnyOf: iki olaydan hangisi önce olursa
            result = yield req | self.env.timeout(self.max_wait_time)

            waited = self.env.now - arrival_time

            if req in result:
                # Temsilci verildi — hizmet başlıyor
                service_time = random.expovariate(1.0 / self.avg_service_time)
                yield self.env.timeout(service_time)

                served = True
                self.total_served += 1

                # Müşteri verisini kaydet
                self.results.append({
                    "customer_id": customer_id,
                    "arrival_time": round(arrival_time, 2),
                    "wait_time": round(waited, 2),
                    "service_time": round(service_time, 2),
                    "status": "Cevaplandı",
                })
            else:
                # Bekleme süresi aşıldı — müşteri terk etti
                self.total_abandoned += 1

                self.results.append({
                    "customer_id": customer_id,
                    "arrival_time": round(arrival_time, 2),
                    "wait_time": round(waited, 2),
                    "service_time": 0.0,
                    "status": "Terk Etti",
                })

    def get_metrics(self) -> dict:
        """
        Simülasyon sonunda özet istatistikleri hesapla ve döndür.
        """
        served_records = [r for r in self.results if r["status"] == "Cevaplandı"]
        abandoned_records = [r for r in self.results if r["status"] == "Terk Etti"]

        # Ortalama bekleme süreleri
        avg_wait_all = (
            sum(r["wait_time"] for r in self.results) / len(self.results)
            if self.results else 0
        )
        avg_wait_served = (
            sum(r["wait_time"] for r in served_records) / len(served_records)
            if served_records else 0
        )
        max_wait = max((r["wait_time"] for r in self.results), default=0)

        # Temsilci kullanım oranı:
        # Toplam hizmet süresi / (temsilci sayısı × simülasyon süresi)
        total_service_time = sum(r["service_time"] for r in served_records)
        utilization = total_service_time / (self.num_agents * self.sim_duration) if self.sim_duration > 0 else 0

        # Ortalama kuyruk uzunluğu
        avg_queue = (
            sum(q for _, q in self.queue_log) / len(self.queue_log)
            if self.queue_log else 0
        )

        return {
            "num_agents": self.num_agents,
            "total_arrivals": self.total_arrivals,
            "total_served": self.total_served,
            "total_abandoned": self.total_abandoned,
            "service_rate": round(self.total_served / self.total_arrivals * 100, 1) if self.total_arrivals > 0 else 0,
            "abandon_rate": round(self.total_abandoned / self.total_arrivals * 100, 1) if self.total_arrivals > 0 else 0,
            "avg_wait_all_min": round(avg_wait_all, 2),
            "avg_wait_served_min": round(avg_wait_served, 2),
            "max_wait_min": round(max_wait, 2),
            "agent_utilization_pct": round(utilization * 100, 1),
            "avg_queue_length": round(avg_queue, 2),
        }
