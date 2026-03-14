from incidents import emergency_data
from implementations import Incident, PoliceUnit, Ambulance, FireDepartment
from base import EmergencyUnit
import math, random

class CaseRegistry:
    """KAPSÜLLEME (Encapsulation): Vaka havuzunu ve bu havuz üzerindeki işlemleri (kayıt, arama, listeleme) tek bir merkezden yöneten Repository sınıfı."""
    
    # Sınıf üzerinden boş bir vaka havuzu nesnesi oluşturur
    @classmethod 
    def initialize_empty(cls):
        return cls()

    # Verilen ID'nin tamsayı ve pozitif olup olmadığını kontrol eder
    @staticmethod 
    def validate_id(v_id):
        return isinstance(v_id, int) and v_id > 0
    
    # Sınıfın vaka listesi ve sevk haritası gibi temel özelliklerini başlatır
    def __init__(self):
        self.case_pool = [] 
        self.deploy_map = {} 

    # Sisteme yeni bir vaka nesnesi dahil eder
    def register_case(self, incident):
        self.case_pool.append(incident)

    # Verilen ID numarasına sahip vaka nesnesini bulur
    def find_case(self, i_id):
        for c in self.case_pool:
            if c.incident_id == i_id: return c
        return None
    
    # Müdahalesi tamamlanmış olan pasif vakaları listeler
    def list_closed_cases(self): return [c for c in self.case_pool if not c.is_active]

    # Müdahale süreci devam eden aktif vakaları listeler
    def list_open_cases(self):
        return [c for c in self.case_pool if c.is_active]

    # Belirli bir vakanın durumunu 'kapalı' olarak günceller
    def resolve_case(self, i_id):
        v = self.find_case(i_id)
        if v: v.close_incident(); return True
        return False

    # Acil müdahale gerektiren yüksek öncelikli vakaları filtreler
    def list_critical_cases(self):
        return [c for c in self.case_pool if c.is_emergency()]

    # Havuzda kayıtlı olan toplam vaka sayısını döndürür
    def total_case_count(self): 
        return len(self.case_pool)

    # Bir vakaya ekip ataması yapar ve ekibi meşgul durumuna getirir
    def deploy_unit_to_case(self, i_id, unit, distance):
        if i_id not in self.deploy_map: self.deploy_map[i_id] = []
        self.deploy_map[i_id].append({"unit": unit, "dist": distance})
        unit.availability = False

    # Vaka sona erdiğinde atanan ekipleri tekrar müsait duruma getirir
    def withdraw_units_from_case(self, i_id):
        units_data = self.deploy_map.get(i_id, [])
        for item in units_data:
            unit_obj = item["unit"]
            unit_obj.availability = True
        if i_id in self.deploy_map:
            del self.deploy_map[i_id]

class UnitRepository:
    """ Sistemdeki tüm acil durum birimlerini (Polis, Ambulans, İtfaiye) yöneten depo sınıfı."""
    # Yeni bir birim deposu nesnesi oluşturur
    @classmethod 
    def create_repository(cls):
        return cls()

    # Girilen birim tipinin sistem tarafından desteklenip desteklenmediğini kontrol eder
    @staticmethod 
    def is_valid_type(u_type):
        return u_type in ["Police", "Ambulance", "FireDepartment", "TrafficPolice"]

    # Deponun birim listesini boş olarak başlatır
    def __init__(self):
        self.units = [] 

    # Depoya yeni bir görevli birim nesnesi kaydeder
    def register_unit(self, unit):
        self.units.append(unit)

    # Vaka türüne uygun ve konuma en yakın müsait birimi tespit eder
    def find_best_unit(self, incident):
        müsaitler = self.list_idle_units()
        best_unit = None
        min_dist = float('inf')

        for unit in müsaitler:
            response = unit.handle_incident(incident)
            if "sevk edildi" in response or "yönlendirildi" in response or "çıktı" in response:
                unit.availability = True 
                dist = EmergencyUnit.distance_between(unit.current_location, incident.current_location)
                if dist < min_dist:
                    min_dist = dist
                    best_unit = unit
        return best_unit, min_dist

    # Şu an herhangi bir görevde olmayan tüm birimleri listeler
    def list_idle_units(self):
        return [u for u in self.units if u.availability]

    # Göreve çıkmaya hazır olan birimlerin toplam sayısını döndürür
    def count_available_units(self):
        return len(self.list_idle_units())

    # Belirli bir koordinata en yakın olan müsait birimi bulur
    def find_nearest_available_unit(self, location):
        müsaitler = self.list_idle_units()
        if not müsaitler: return None
        return min(müsaitler, key=lambda u: EmergencyUnit.distance_between(u.current_location, location))
    
class EmergencyDispatchService:
    """Vaka ve Birim depolarını kullanarak sevk işlemlerini gerçekleştiren servis sınıfı."""

    # Servisin çalışması için gerekli olan kayıt ve birim depolarını bağlar
    def __init__(self, case_registry, unit_repository):
        self.case_registry = case_registry
        self.unit_repo = unit_repository

    # Belirli bir vakaya en uygun tek bir ekibi yönlendirir
    def dispatch_single_case(self, i_id):
        vaka = self.case_registry.find_case(i_id)
        if not vaka: return "Vaka Yok"
        
        ekip, mesafe = self.unit_repo.find_best_unit(vaka)
        
        if ekip:
            vaka.activate()
            self.case_registry.deploy_unit_to_case(i_id, ekip, mesafe)
            
            r_type = ekip.unit_type
            if "Traffic" in r_type: r_type = "TrafficPolice"
            rapor = random.choice(emergency_data["rapor_havuzu"].get(r_type, ["Müdahale yapıldı."]))
            
            if any(k in rapor.lower() for k in ["hastane", "sevk"]):
                vaka.transfer_incident("Hastane")
            elif any(k in rapor.lower() for k in ["karakol", "gözaltı"]):
                vaka.transfer_incident("Emniyet")
            else:
                vaka.close_incident()
                
            return f"Birim: {ekip.unit_id} ({ekip.unit_type}) | Mesafe: {mesafe:.2f} | Rapor: {rapor}"
        return "Uygun ve müsait birim bulunamadı."
    
    # Mevcut acil sevk servisinin resmi adını döndürür
    @classmethod 
    def get_service_name(cls):
        return "Hitit Acil Sevk Servisi"

    # Müdahale mesafesinin belirlenen limitler dahilinde olup olmadığını kontrol eder
    @staticmethod 
    def is_within_range(distance, limit=200):
        return distance < limit
    
class DispatchStatistics:
    """SİSTEM ANALİZİ: Sevk edilen vakalar ve birim kullanım yoğunluğu hakkında istatistik tutar."""
    # İstatistik sistemini takip etmek için yeni bir nesne oluşturur
    @classmethod 
    def start_stats(cls):
        return cls()

    # İstatistiklerin kapsadığı zaman dilimi hakkında bilgi verir
    @staticmethod 
    def get_standard_note():
        return "İstatistikler 24 saatlik periyodu kapsar."

    # Sevk günlüğü ve birim kullanım sayaçlarını başlatır
    def __init__(self):
        self.dispatch_log = [] 
        self.unit_usage = {} 

    # Gerçekleşen sevk işlemini günlüğe kaydeder ve istatistikleri günceller
    def log_dispatch(self, incident, unit):
        self.dispatch_log.append({
            "incident_id": incident.incident_id,
            "incident_type": incident.incident_type,
            "unit_id": unit.unit_id,
            "unit_type": unit.unit_type
        })
        self.unit_usage[unit.unit_id] = self.unit_usage.get(unit.unit_id, 0) + 1

    # Sistemde şu ana kadar yapılmış olan toplam sevk sayısını döndürür
    def total_dispatches(self):
        return len(self.dispatch_log)

    # Göreve en sık çağrılan birimin kimliğini tespit eder
    def most_used_unit(self):
        if not self.unit_usage:
            return None
        return max(self.unit_usage, key=self.unit_usage.get)

class MultiUnitDispatchService(EmergencyDispatchService):
    """ KALITIM (Inheritance): EmergencyDispatchService sınıfından türetilmiştir. Büyük vakalarda birden fazla birim sevk etme yeteneğine sahiptir. """
    # Üst sınıfın özelliklerini devralır ve istatistik modülünü ekler
    def __init__(self, case_registry, unit_repository):
        super().__init__(case_registry, unit_repository)
        self.stats = DispatchStatistics()

    # Kritik vakalar için aynı anda birden fazla ekibi olay yerine yönlendirir
    def dispatch_multiple_units(self, i_id):
        vaka = self.case_registry.find_case(i_id)
        if not vaka: return "Vaka bulunamadı."
        
        vaka.activate() 
        uygun_birimler = self.unit_repo.list_idle_units() 
        
        if not uygun_birimler: return "Müsait ekip yok."
            
        gonderilenler = []
        for unit in uygun_birimler[:3]:
            self.case_registry.deploy_unit_to_case(i_id, unit, 0)
            self.stats.log_dispatch(vaka, unit)
            gonderilenler.append(unit.unit_id)
            
        return f"Vaka {i_id} için {len(gonderilenler)} birim sevk edildi: {gonderilenler}"
    
    # Tek bir vaka için görevlendirilebilecek maksimum ekip sayısını bildirir
    @classmethod 
    def get_max_units_per_dispatch(cls):
        return 3

    # Vakanın karmaşıklık düzeyine göre çoklu ekip gerekip gerekmediğine karar verir
    @staticmethod 
    def is_complex_incident(vaka):
        return vaka.priority_level >= 4
    
class TrafficAwareDispatchService(EmergencyDispatchService):
    """POLİMORFİZM (Method Overriding): Trafik kazalarında farklı bir sevk mantığı uygulamak için ana sınıfın dispatch_single_case metodunu ezer."""
    # Trafik kazası içeren vakalarda öncelikle trafik polislerini görevlendirir
    def dispatch_single_case(self, i_id):
        vaka = self.case_registry.find_case(i_id)
        if not vaka: return "Vaka bulunamadı."

        if "trafik" in vaka.incident_type.lower():
            trafik_birimleri = [
                u for u in self.unit_repo.list_idle_units()
                if u.unit_type == "Police"
            ]
            if trafik_birimleri:
                unit = trafik_birimleri[0]
                self.case_registry.deploy_unit_to_case(i_id, unit, 0)
                return f"Trafik vakası → Polis {unit.unit_id} öncelikli sevk edildi."

        return super().dispatch_single_case(i_id)

class CaseAnalyticsService:
    """Vakalar üzerinde veri analizi ve raporlama yapan servis."""
    # Vaka sicil deposunu kullanarak analiz servisini yapılandırır
    @classmethod 
    def build_service(cls, registry):
        return cls(registry)

    # Analiz raporlarının altına eklenen standart doğrulama notunu verir
    @staticmethod 
    def analytics_footer():
        return "Veriler anlık olarak CaseRegistry üzerinden çekilmektedir."
    
    # Analiz edilecek vaka deposunu nesneye bağlar
    def __init__(self, case_registry):
        self.case_registry = case_registry

    # Sistemde şu an aktif olarak işlem gören vaka sayısını hesaplar
    def count_active_cases(self):
        return len(self.case_registry.list_open_cases())

    # Başarıyla sonuçlandırılmış ve kapatılmış vaka sayısını hesaplar
    def count_closed_cases(self):
        return len([c for c in self.case_registry.case_pool if not c.is_active])

    # Aktif vakalar arasında müdahale önceliği en yüksek olanı tespit eder
    def highest_priority_case(self):
        aktifler = self.case_registry.list_open_cases()
        if not aktifler: return None
        return max(aktifler, key=lambda c: c.priority_level)

    # Tüm vakaların durumlarını özetleyen kapsamlı bir rapor sunar
    def case_summary_report(self):
        return {
            "total": len(self.case_registry.case_pool),
            "active": self.count_active_cases(),
            "closed": self.count_closed_cases()
        }

class UnitAnalyticsService:
    """Birimlerin doluluk oranlarını ve durum haritalarını analiz eder."""
    
    # Analiz edilecek birim deposunu nesneye bağlar
    def __init__(self, unit_repository):
        self.unit_repo = unit_repository

    # Sistem genelinde görev bekleyen müsait birim sayısını verir
    def available_unit_count(self):
        return self.unit_repo.count_available_units()

    # Şu an bir vakada görevli olan (meşgul) tüm birimleri listeler
    def busy_units(self):
        return [u for u in self.unit_repo.units if not u.availability]

    # Her birimin ID'sini ve çalışma durumunu içeren bir harita oluşturur
    def unit_status_map(self):
        return {
            u.unit_id: ("Müsait" if u.availability else "Görevde")
            for u in self.unit_repo.units
        }
    
    # Birim deposu üzerinden yeni bir analiz nesnesi oluşturur
    @classmethod 
    def create_analyzer(cls, repo):
        return cls(repo)
    
    # Sistemin yoğunluk analizi için kullandığı standart eşik değerini bildirir
    @staticmethod 
    def get_load_threshold():
        return 0.8 

# Yeni girilen vaka bilgilerini fiziksel veritabanı dosyasına kalıcı olarak işler
def kalici_vaka_kaydet(yeni_vaka):
    import os
    import incidents
    
    if not hasattr(incidents, 'kullanicinin_ekledigi_vakalar'):
        incidents.kullanicinin_ekledigi_vakalar = []
    incidents.kullanicinin_ekledigi_vakalar.append(yeni_vaka)
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(current_dir, "incidents.py")
    
    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    new_lines = []
    for line in lines:
        if "kullanicinin_ekledigi_vakalar = [" in line:
            new_lines.append("kullanicinin_ekledigi_vakalar = [\n")
            for vaka in incidents.kullanicinin_ekledigi_vakalar:
                new_lines.append(f"    {vaka},\n")
            new_lines.append("]\n")
            break
        else:
            new_lines.append(line)
            
    with open(file_path, "w", encoding="utf-8") as f:
        f.writelines(new_lines)