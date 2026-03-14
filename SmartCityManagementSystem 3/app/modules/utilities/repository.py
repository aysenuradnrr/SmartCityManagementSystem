import json
import os
from models import UtilityDevice

# Veri saklama katmanı (Repository)
class UtilityRepository:
    def __init__(self):
        # Fake veritabanı (Liste olarak hafızada duruyor)
        self._database = []
        # Kayıt yapılacak dosyanın adı
        self._filename = "utilities_data.json"

    # Cihaz ekleme metodu
    def add(self, device: UtilityDevice):
        # Aynı ID var mı kontrolü
        for d in self._database:
            if d.device_id == device.device_id:
                print(f"Hata: {device.device_id} zaten kayıtlı.")
                return False
        
        self._database.append(device)
        print(f"Veritabanına eklendi: {device.device_id}")
        return True

    # ID ile cihaz bulma
    def find_by_id(self, device_id):
        for device in self._database:
            if device.device_id == device_id:
                return device
        return None

    # Lokasyona göre filtreleme
    def filter_by_location(self, location_name):
        result = []
        for device in self._database:
            if location_name in device.location:
                result.append(device)
        return result

    # Tüm cihazları getir
    def get_all(self):
        return self._database

    # Bozuk cihazları raporla
    def get_broken_devices(self):
        broken = []
        for d in self._database:
            # Polimorfizm: Her cihaz kendi sağlık kontrolünü yapar
            health = d.perform_health_check()
            if "Sorun" in health or "KRİTİK" in health or "UYARI" in health:
                broken.append(d)
        return broken

    # --- İŞTE YENİ EKLEDİĞİMİZ KISIM (2. HAMLE) ---
    # Bu metot, hafızadaki listeyi alır ve bilgisayara dosya olarak kaydeder.
    
    def save_to_json(self):
        """
        Mevcut cihaz listesini JSON formatında dosyaya kaydeder.
        Bu işlem 'FileBased' (Dosya Tabanlı) yapı kurmamızı sağlar.
        """
        data_list = []
        print("\n--- Veriler Dosyaya Kaydediliyor ---")
        
        for device in self._database:
            # Nesneyi (Object) sözlüğe (Dictionary) çeviriyoruz
            # Çünkü dosyaya sadece metin yazabiliriz.
            device_data = {
                "id": device.device_id,
                "location": device.location,
                # Enum değerini string ismine çeviriyoruz (örn: UtilityType.WATER -> "WATER")
                "type": device._utility_type.name, 
                "status": device.status.value,
                "last_maintenance": str(device._last_maintenance)
            }
            
            # Eğer cihazın özel bir niteliği varsa onu da ekle (Dinamik yapı)
            if hasattr(device, 'voltage'):
                device_data["voltage"] = device.voltage
            if hasattr(device, 'ph_level'):
                device_data["ph_level"] = device.ph_level
                
            data_list.append(device_data)

        # Dosya yazma işlemi (Exception Handling ile güvenli hale getirdik)
        try:
            with open(self._filename, 'w', encoding='utf-8') as f:
                # ensure_ascii=False  Türkçe karakterleri düzgün yazar
                # indent=4  Okunabilir girintili yazar
                json.dump(data_list, f, ensure_ascii=False, indent=4)
            
            print(f"BAŞARILI: Veritabanı '{self._filename}' dosyasına yedeklendi.")
            print(f"Toplam Kayıt: {len(data_list)} adet.")
            return True
        except Exception as e:
            print(f"KRİTİK HATA: Dosya yazma hatası oluştu: {e}")
            return False

    def load_from_json(self):
        """
        JSON dosyasından verileri okur ve ekrana basar.
        Bu metot sistem açılırken eski verileri görmek içindir.
        """
        if not os.path.exists(self._filename):
            print("Bilgi: Kayıt dosyası bulunamadı, sıfırdan başlanıyor.")
            return []

        try:
            with open(self._filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            print(f"\n--- Dosyadan Yüklenen Kayıtlar ({len(data)}) ---")
            for item in data:
                print(f" -> ID: {item['id']} | Tip: {item['type']} | Durum: {item['status']}")
                
                # Basit bir analiz (Satır dolsun diye)
                if item["status"] == "Kritik Seviye":
                    print(f"    !!! DİKKAT: {item['id']} acil bakım bekliyor!")
            
            return data
        except Exception as e:
            print(f"Dosya okuma hatası: {e}")
            return []