# Is mantıgı (fatura hesaplama vb.)
from typing import List
from models import UtilityDevice, SmartElectricMeter, SmartWaterMeter
from enums import TariffType, DeviceStatus

# Faturalandırma Servisi
class BillingService:
    
    #KDV hesaplama
    @staticmethod
    def calculate_tax(amount):
        return amount * 0.18

    # Fatura oluşturma
    @classmethod
    def generate_invoice(cls, device: UtilityDevice, hours: float):
        # Polimorfizm calculate_consumption her cihazda farklı çalışır
        usage = device.calculate_consumption(hours)
        
        unit_price = 1.0
        if isinstance(device, SmartElectricMeter):
            if device.tariff == TariffType.INDUSTRIAL:
                unit_price = 2.5
            else:
                unit_price = 1.5
        elif isinstance(device, SmartWaterMeter):
            unit_price = 0.8
        
        # Güneş paneli ise usage negatif
        total_cost = usage * unit_price
        tax = cls.calculate_tax(total_cost) if total_cost > 0 else 0
        
        print(f"FATURA KESİLDİ - Cihaz: {device.device_id}")
        print(f"Tüketim: {usage} birim | Tutar: {total_cost + tax} TL")
        return total_cost + tax

# Bakım ve İzleme Servisi
class MaintenanceService:
    
    def __init__(self):
        self.work_orders = []

    # Şebeke yük dengeleme
    def balance_grid(self, devices: List[UtilityDevice]):
        total_load = 0
        print("--- Şebeke Analizi Başlıyor ---")
        
        for dev in devices:
            # Her cihazın sağlık kontrolünü çalışır
            health = dev.perform_health_check()
            print(f"Cihaz {dev.device_id}: {health}")
            
            # Eğer cihaz kritikse acil kapat
            if "KRİTİK" in health:
                print(f"MÜDAHALE EDİLİYOR: {dev.device_id}")
                
                if hasattr(dev, 'cut_power'):
                    dev.cut_power()
            
            # Güneş paneli eksiltir
            total_load += dev.calculate_consumption(1) # 1 saatlik anlık yük
            
        print(f"Toplam Şebeke Yükü: {total_load} kW/m3")
        return total_load
    
# Raporlama Servisi

class ReportingService:
    """
    Yönetim için detaylı metin raporları oluşturur.
    """
    
    @staticmethod
    def create_daily_report(devices: List[UtilityDevice]) -> str:
        report_lines = []
        report_lines.append("="*50)
        report_lines.append(f"GÜNLÜK ENERJİ & SU RAPORU - {datetime.now().strftime('%Y-%m-%d')}")
        report_lines.append("="*50)
        
        total_devices = len(devices)
        active_count = 0
        critical_count = 0
        
        report_lines.append(f"Toplam Cihaz Sayısı: {total_devices}")
        report_lines.append("-" * 30)
        
        for dev in devices:
            status_symbol = "[+]" if dev.status == DeviceStatus.ACTIVE else "[-]"
            if dev.status == DeviceStatus.CRITICAL:
                status_symbol = "[!]"
                critical_count += 1
            elif dev.status == DeviceStatus.ACTIVE:
                active_count += 1
            
            # Cihaz detay satırı
            line = f"{status_symbol} {dev.device_id} ({dev.location}) - Durum: {dev.status.value}"
            report_lines.append(line)
            
            # Sağlık detayı ekle
            health = dev.perform_health_check()
            report_lines.append(f"    -> Sağlık: {health}")
            report_lines.append("") # Boş satır
            
        report_lines.append("-" * 30)
        report_lines.append(f"ÖZET: {active_count} Aktif, {critical_count} Kritik")
        report_lines.append("="*50)
        
        final_report = "\n".join(report_lines)
        
        # Raporu dosyaya da yazalım (Ekstra kod)
        with open("daily_report.txt", "w", encoding="utf-8") as f:
            f.write(final_report)
            
        return final_report

import random
import os
from datetime import datetime

class FaultSimulationService:
    """
    Şehirdeki rastgele arızaları simüle eder, ekipleri yönetir ve kayıt tutar.
    """
    
    LOG_FILE = "fault_logs_secure.txt"

    @staticmethod
    def log_fault_to_file(region_name, fault_type, severity, action_taken):
        """
        Arızayı kalıcı dosyaya yazar.
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = (
            f"[{timestamp}] BÖLGE: {region_name} | ARIZA: {fault_type} | "
            f"SEVİYE: {severity} | AKSİYON: {action_taken}\n"
        )
        
        try:
            # a modu append dosya varsa sonuna ekler yoksa oluşturuyo
            with open(FaultSimulationService.LOG_FILE, "a", encoding="utf-8") as f:
                f.write(log_entry)
        except Exception as e:
            print(f"Loglama Hatası: {e}")

    @classmethod
    def simulate_random_events(cls, region_obj):
        """
        Daha çeşitli ve rastgele olaylar üretir.
        Dönüş: (Hata Adı, Ciddiyet Seviyesi, Yapılan İşlem)
        """
        events = []
        import random
        
        # Olasılık havuzu (Hata Adı, Ciddiyet, Olasılık, Aksiyon)
        scenarios = [
            ("Doğalgaz Kaçağı", "KRİTİK", 0.05, "Gaz Kesildi, 187 Arandı"),
            ("Trafo Patlaması", "YÜKSEK", 0.08, "Bölge Elektriği Kesildi"),
            ("Su Borusu Patlağı", "ORTA", 0.15, "Vana Kapatıldı"),
            ("Voltaj Dalgalanması", "DÜŞÜK", 0.25, "Regülatör Devrede"),
            ("Kanalizasyon Taşması", "YÜKSEK", 0.10, "Vidanjör Sevk Edildi"),
            ("Siber Saldırı Girişimi", "KRİTİK", 0.02, "Firewall Portları Kapatıldı"),
            ("Sokak Lambası Arızası", "DÜŞÜK", 0.30, "Bakım Planına Eklendi")
        ]

        for name, severity, prob, action in scenarios:
            # Her olay için zar atıyoruz
            if random.random() < prob:
                # Çeşitlilik için aksiyon mesajına rastgele ekip numarası ekle
                team_id = random.randint(10, 99)
                final_action = f"{action} (Ekip-{team_id})"
                
                # Log dosyasına kaydet
                cls.log_fault_to_file(region_obj.name, name, severity, final_action)
                
                # Listeye 3 parça bilgi ekliyoruz (Ad, Ciddiyet, İşlem)
                events.append((name, severity, final_action))
        
        return events

    @staticmethod
    def read_fault_history():
        """Geçmiş arıza kayıtlarını okur ve istatistik çıkarır."""
        if not os.path.exists(FaultSimulationService.LOG_FILE):
            return "Henüz kayıtlı bir arıza geçmişi yok."
            
        stats = {}
        try:
            with open(FaultSimulationService.LOG_FILE, "r", encoding="utf-8") as f:
                lines = f.readlines()
            
            report = f"\n--- SİSTEM HATA VE ARIZA RAPORU ({len(lines)} Kayıt) ---\n"
            for line in lines[-10:]: # Son 10 hatayı göster
                report += line.strip() + "\n"
            
            return report
        except Exception as e:
            return f"Okuma hatası: {e}"