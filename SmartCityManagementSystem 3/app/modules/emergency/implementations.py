from base import EmergencyUnit
import time, random

class Incident:
    # Verilen sözlük verisinden otomatik vaka nesnesi üretir
    @classmethod
    def from_dict(cls, data):
        return cls(
            data.get("id"),
            data.get("isim", "Bilinmeyen Vaka"),
            data.get("loc", (0, 0)),
            data.get("injury", False),
            data.get("fire", False),
            data.get("description", ""),
            data.get("priority", 1)
        )

    # Vaka öncelik seviyesinin 1-5 aralığında olup olmadığını doğrular
    @staticmethod
    def validate_priority(level):
        return 1 <= level <= 5
    
    # Vakanın temel özelliklerini ve başlangıç durumlarını yapılandırır
    def __init__(self, incident_id, incident_type, current_location, has_injury=False, has_fire=False, description="", priority_level=1):
        # KAPSÜLLEME: Tüm alanlar private (_ ile başlıyor), dış erişim property ile sağlanıyor
        self._incident_id = incident_id
        self._incident_type = incident_type
        self._current_location = current_location
        self._has_injury = has_injury
        self._has_fire = has_fire
        self._description = description
        self._priority_level = priority_level
        self._is_active = False
        self._status_detail = "İhbar alındı, ekip bekleniyor (Beklemede)"


    # Vakanın yaralı bilgisine güvenli erişim sağlar
    @property
    def has_injury(self): 
        return self._has_injury

    # Vakanın yangın bilgisine güvenli erişim sağlar
    @property
    def has_fire(self): 
        return self._has_fire

    # Vakanın benzersiz kimlik numarasını döndürür
    @property
    def incident_id(self): 
        return self._incident_id

    # Vakanın türünü (Hırsızlık, Yangın vb.) döndürür
    @property
    def incident_type(self): 
        return self._incident_type

    # Vakanın gerçekleştiği koordinat bilgisini döndürür
    @property
    def current_location(self): 
        return self._current_location

    # Vakanın müdahale öncelik derecesini döndürür
    @property
    def priority_level(self): 
        return self._priority_level

    # Vakanın şu an aktif olup olmadığını döndürür
    @property
    def is_active(self): 
        return self._is_active

    # Vakanın aktiflik durumunu kontrollü bir şekilde günceller
    @is_active.setter
    def is_active(self, value): 
        self._is_active = value

    # Vakayı aktif duruma getirir ve detaylı bir not ekler
    def activate(self, note="Ekip yolda, vaka şu an AKTİF"):
        self._is_active = True
        self._status_detail = note

    # Vakayı pasif duruma getirir ve çözüm notunu kaydeder
    def close_incident(self, note="Vaka olay yerinde çözüldü (Kapalı)"):
        self._is_active = False
        self._status_detail = note

    # Vakanın başka bir merkeze sevk edildiğini işaretler
    def transfer_incident(self, destination):
        self._is_active = True
        self._status_detail = f"Sevk Edildi: {destination} (İşlem Devam Ediyor)"

    # Vakanın türü, durumu ve detaylarını içeren raporu döndürür
    def get_status(self):
        durum = "AKTİF" if self._is_active else "KAPALI"
        return f"{self._incident_type} | Durum: {durum} | Detay: {self._status_detail}"

    # Vakanın hayati tehlike veya yangın içerip içermediğini kontrol eder
    def is_emergency(self):
        return self._has_injury or self._has_fire or self._priority_level >= 4

    # Vakanın ID, tür ve öncelik bilgilerini içeren kısa özetini döndürür
    def get_summary(self):
        durum = "Aktif" if self._is_active else "Kapalı"
        return f"ID: {self._incident_id} | Tür: {self._incident_type} | Durum: {durum} | Öncelik: {self._priority_level}"

    # Vaka türüne göre müdahale sonucunu belirleyen mantığı çalıştırır
    def resolve_incident(self):
        if self._incident_type == "MedicalEmergency" and self._has_injury:
            return "Kritik müdahale: Yaralı stabilize edilerek HASTANEYE sevk edildi."
        return "Müdahale tamamlandı, risk ortadan kalktığı için vaka yerinde kapatıldı."
    
class PoliceUnit(EmergencyUnit):
    
    # Polis birimini kimlik ve konumuyla başlatır
    def __init__(self, unit_id, current_location, availability=True):
        super().__init__(unit_id, "Police", current_location, availability)
        self._handled_cases = []

    # Vakayı polis yetki alanına göre değerlendirir ve müdahale kararını verir
    def handle_incident(self, incident):
        v_ad = incident.incident_type.lower()
        asayis = ["hırsızlık", "saldırı", "kavga", "şüpheli", "soygun", "tecavüz", "gasp", "tehdit", "cinayet"]
        if any(x in v_ad for x in asayis):
            self.availability = False
            return f"Asayiş Ekibi {self.unit_id} sevk edildi."
        return "Yetki dışı."

    # Polis biriminin kimlik, müsaitlik ve konum bilgilerini raporlar
    def report_status(self):
        status = "Müsait" if self.availability else "Görevde"
        return f"Polis {self.unit_id} | Durum: {status} | Konum: {self.current_location}"

    # Birimin silah ve güvenlik ekipmanlarını denetler
    def weapon_safety_check(self):
        return "Birim silah ve teçhizat güvenliği kontrol edildi. Standartlara uygun."

    # Telsiz iletişim kanallarının güvenliğini denetler
    def radio_comms_status(self):
        return "Telsiz kanalları kriptolu iletişim için stabilize edildi."

    # Tamamlanan devriye kayıtlarını ana veritabanına aktarır
    def patrol_log_update(self):
        return "Devriye kayıtları merkezi veri tabanına senkronize edildi."
    
    # Sınıf üzerinden yeni bir polis devriye nesnesi oluşturur
    @classmethod
    def create_patrol(cls, unit_id, loc):
        return cls(unit_id, loc)

    # Polis ekiplerinin uyması gereken müdahale protokolünü döndürür
    @staticmethod
    def protocol_info():
        return "Protokol: Güvenli bölge oluştur ve merkezle irtibat kur."


class Ambulance(EmergencyUnit):
    
    # Sağlık birimini (ambulans) kimlik ve konumuyla başlatır
    def __init__(self, unit_id, current_location, availability=True):
        super().__init__(unit_id, "Ambulance", current_location, availability)
        self._handled_cases = []

    # Vakayı sağlık/yaralanma durumuna göre değerlendirip sevk kararı verir
    def handle_incident(self, incident):
        v_ad = incident.incident_type.lower()
        saglik = ["kalp", "zehirlenme", "düşme", "yaralanma", "bayılma", "nefes", "kanama", "şok", "yaralı"]
        if incident.has_injury or any(x in v_ad for x in saglik):
            self.availability = False
            return f"Sağlık Ekibi {self.unit_id} acil müdahale için çıktı."
        return "Tıbbi destek gerekmiyor."

    # Ambulansın güncel görev ve müsaitlik durumunu döndürür
    def report_status(self):
        status = "Müsait" if self.availability else "Görevde"
        return f"Ambulans {self.unit_id} | Durum: {status}"

    # Araç içindeki ilaç ve tıbbi malzeme stoğunu kontrol eder
    def medical_inventory_check(self):
        return "İlaç ve sarf malzeme stoğu kontrol edildi. Eksik bulunmuyor."

    # Araçtaki oksijen tüpünün basınç değerini simüle ederek ölçer
    def oxygen_tank_pressure(self):
        return f"Oksijen tüpü basıncı: {random.randint(180, 200)} bar. İdeal seviye."

    # Defibrilatör cihazının operasyonel uygunluğunu test eder
    def defibrillator_calibration(self):
        return "Defibrilatör cihazı kendi kendini test etti, kullanıma hazır."
    
    # Standart bir acil müdahale ilk yardım ipucu döndürür
    @staticmethod
    def first_aid_tip():
        return "UYARI: Yaralıyı hareket ettirmeden önce stabilize edin."
    
    # Sınıf üzerinden yeni bir tıbbi müdahale birimi nesnesi oluşturur
    @classmethod
    def start_medical_service(cls, unit_id, loc):
        return cls(unit_id, loc)
    

class FireDepartment(EmergencyUnit):
    
    # İtfaiye birimini kimlik ve konumuyla başlatır
    def __init__(self, unit_id, current_location, availability=True):
        super().__init__(unit_id, "FireDepartment", current_location, availability)
        self._handled_cases = []

    # Vakanın yangın veya arama-kurtarma yetkisinde olup olmadığını denetler
    def handle_incident(self, incident):
        v_ad = incident.incident_type.lower()
        yangin = ["yangın", "patlama", "sızıntı", "çökme", "mahsur", "tüp", "trafo", "baca", "çatı"]
        if incident.has_fire or any(x in v_ad for x in yangin):
            self.availability = False
            return f"İtfaiye Ekibi {self.unit_id} alevlere müdahale için sevk edildi."
        return "İtfaiye gereksiz."

    # İtfaiye biriminin mevcut müdahale durumunu raporlar
    def report_status(self):
        status = "Müsait" if self.availability else "Görevde"
        return f"İtfaiye {self.unit_id} | Durum: {status}"

    # Araçtaki su pompası sisteminin basınç kapasitesini test eder
    def water_pump_test(self):
        return "Yüksek basınçlı su pompası sistemi test edildi. Aktif."

    # Hidrolik yangın merdiveninin çalışabilirliğini denetler
    def ladder_mechanism_check(self):
        return "Hidrolik merdiven mekanizması yağlandı ve test sürüşü yapıldı."
    
    # Müdahale edilen standart yangın türlerini listeler
    @staticmethod
    def fire_types():
        return ["A:Katı", "B:Sıvı", "C:Gaz"]
    
    # Sınıf üzerinden yeni bir itfaiye müfrezesi nesnesi oluşturur
    @classmethod
    def create_squad(cls, unit_id, loc):
        return cls(unit_id, loc)

class TrafficPoliceUnit(PoliceUnit):
    # Sınıf üzerinden yeni bir trafik denetim noktası nesnesi oluşturur
    @classmethod 
    def create_checkpoint(cls, unit_id, loc):
        return cls(unit_id, loc)

    # Trafik yönetimi için kullanılan standart yol durum kodlarını döndürür
    @staticmethod 
    def road_codes():
        return {"K1": "Kaza Nedeniyle Kapalı", "Y1": "Yoğun Trafik"}

    # Trafik polisi birimini başlatır ve trafik sayaçlarını kurar
    def __init__(self, unit_id, current_location):
        super().__init__(unit_id, current_location)
        self.assigned_accidents = []
        self.road_control_count = 0

    # Vakayı trafik kazası veya yol güvenliği kapsamında değerlendirir
    def handle_incident(self, incident):
        v_ad = incident.incident_type.lower()
        if any(x in v_ad for x in ["kaza", "trafik", "yol", "lastik", "bariyer"]):
            self.availability = False
            return f"Trafik Polisi {self.unit_id} yönlendirildi."
        return "Trafik birimi alanı değil."

    # Trafik polisinin kimlik ve güncel müdahale durumunu raporlar
    def report_status(self):
        durum = "Müsait" if self.availability else "Görevde"
        return f"Trafik Polisi {self.unit_id} | Durum: {durum}"

class IncidentHistory:
    # Sınıf üzerinden yeni bir vaka günlüğü yöneticisi nesnesi oluşturur
    @classmethod 
    def start_logger(cls):
        return cls()

    # Sistemin o anki saatini kayıtlar için damga olarak döndürür
    @staticmethod 
    def get_timestamp():
        return time.strftime("%H:%M:%S")

    # Geçmiş vaka kayıtları listesini başlatır
    def __init__(self):
        self.history_log = []

    # Birimin müdahale ettiği vakayı zaman damgasıyla günlüğe işler
    def log_unit(self, unit, incident):
        self.history_log.append({
            "incident_id": incident.incident_id,
            "unit_id": unit.unit_id,
            "unit_type": unit.unit_type
        })

    # Şu ana kadar kaydedilmiş olan tüm müdahale geçmişini döndürür
    def list_history(self):
        return self.history_log


class IncidentAnalyzer:
    # Analiz raporunun başlık metnini döndürür
    @classmethod 
    def get_report_title(cls):
        return "VAKA ANALİZ RAPORU"

    # Vakanın türüne bakarak bir trafik kazası olup olmadığını belirler
    @staticmethod
    def is_traffic_accident(incident):
        return "trafik" in incident.incident_type.lower()

    # Vaka içeriğine göre birden fazla ekip gerekip gerekmediğine karar verir
    @staticmethod
    def needs_multiple_units(incident):
        return incident.has_fire or incident.has_injury

    # Vakanın yangın, yaralanma ve öncelik seviyesine göre aciliyet puanını hesaplar
    @staticmethod
    def priority_score(incident):
        score = incident.priority_level
        if incident.has_fire:
            score += 2
        if incident.has_injury:
            score += 3
        return score
    
class UnitPerformanceTracker:
    # Sınıf üzerinden performans takip sistemini aktive eden nesneyi oluşturur
    @classmethod 
    def boot_tracker(cls):
        return cls()

    # Birimlerin başarılı sayılması için gereken günlük operasyon sınırını döndürür
    @staticmethod 
    def success_threshold():
        return "Eşik Değer: 5 Operasyon/Gün"
    
    # Performans verilerini tutan sözlüğü başlatır
    def __init__(self):
        self.performance = {}

    # Gerçekleşen operasyonu ilgili birimin performans kaydına ekler
    def register_operation(self, unit):
        if unit.unit_id not in self.performance:
            self.performance[unit.unit_id] = 0
        self.performance[unit.unit_id] += 1

    # Belirli bir birimin şu ana kadarki toplam operasyon puanını getirir
    def get_unit_score(self, unit_id):
        return self.performance.get(unit_id, 0)

    # Sistemdeki tüm birimlerin performans puanlarını liste olarak döndürür
    def list_all_scores(self):
        return self.performance