
import random
from base import UtilityDevice
from enums import UtilityType, DeviceStatus, TariffType
from exceptions import NegativeValueError, CriticalLevelError

# Elektrik sayacı sınıfı
class SmartElectricMeter(UtilityDevice):
    def __init__(self, device_id, location, voltage=220):
        super().__init__(device_id, location, UtilityType.ELECTRICITY)
        self._voltage = voltage
        self._current_usage = 0.0
        self._tariff = TariffType.RESIDENTIAL
        self._total_kwh = 0.0

    @property
    def voltage(self):
        return self._voltage

    @voltage.setter
    def voltage(self, value):
        if value < 0:
            raise NegativeValueError(value, "Voltaj")
        if value > 250:
            self.status = DeviceStatus.CRITICAL
            print(f"UYARI: {self.device_id} cihazında yüksek voltaj!")
        self._voltage = value

    @property
    def tariff(self):
        return self._tariff

    @tariff.setter
    def tariff(self, new_tariff):
        self._tariff = new_tariff
        print(f"Tarife güncellendi: {new_tariff.value}")

    def calculate_consumption(self, hours):
        if self.status == DeviceStatus.OFFLINE:
            return 0.0
        # amper rastgele 5-10 arası 
        amps = random.uniform(5, 10)
        power_kw = (self._voltage * amps) / 1000
        consumption = power_kw * hours
        self._total_kwh += consumption
        return round(consumption, 2)

    # sağlık kısmı
    def perform_health_check(self):
        issues = []
        if self._voltage < 180:
            issues.append("Düşük Voltaj")
        if self._voltage > 240:
            issues.append("Yüksek Voltaj")
        
        if not issues:
            return "Sistem Stabil"
        return f"Sorunlar: {', '.join(issues)}"

    def cut_power(self):
        self.status = DeviceStatus.OFFLINE
        self._current_usage = 0
        print(f"{self.device_id} elektriği kesildi.")

# Akıllı Su Sayacı ve Kalite Sensörü
class SmartWaterMeter(UtilityDevice):
    def __init__(self, device_id, location):
        super().__init__(device_id, location, UtilityType.WATER)
        self._ph_level = 7.0
        self._pressure = 4.0 
        self._valve_open = True
        self._contamination_detected = False

    # ph seviye
    @property
    def ph_level(self):
        return self._ph_level

    # ph seviyesi kontrolü 
    @ph_level.setter
    def ph_level(self, value):
        if value < 0 or value > 14:
            raise ValueError("pH 0-14 arasında olmalı")
        if value < 6.5 or value > 8.5:
            self._contamination_detected = True
            print("UYARI: Su kalitesi bozuldu!")
        else:
            self._contamination_detected = False
        self._ph_level = value

    # Basınç kontrol kısmı 
    @property
    def pressure(self):
        return self._pressure

    @pressure.setter
    def pressure(self, value):
        if value < 0:
            raise NegativeValueError(value, "Basınç")
        if value > 10:
            raise CriticalLevelError(value, 10)
        self._pressure = value

    def calculate_consumption(self, hours):
        if not self._valve_open:
            return 0.0
        # saatte ortalama 0.5 m3 su koydum
        flow_rate = 0.5 * (self._pressure / 4.0)
        return round(flow_rate * hours, 3)

    def perform_health_check(self):
        if self._contamination_detected:
            return "Sorun: Su Kirliliği Tespit Edildi"
        if self._pressure < 1.0:
            return "uyarı : düşük Basınç"
        return "Su sistemi normal."

# Güneş Paneli 
class SolarPanel(UtilityDevice):
    def __init__(self, device_id, location, capacity_kw):
        super().__init__(device_id, location, UtilityType.SOLAR)
        self._capacity_kw = capacity_kw
        self._efficiency = 80.0 # Yüzde
        self._sun_hours = 0

    # Verimlilik ayarı
    @property
    def efficiency(self):
        return self._efficiency

    @efficiency.setter
    def efficiency(self, value):
        if 0 <= value <= 100:
            self._efficiency = value
        else:
            print("Hatalı verimlilik değeri")

    # Override, bu sınıf tüketim olmadan üretiyo
    def calculate_consumption(self, hours):
        # negatif çevirip tüketimi kısıyor gibi oluyor
        production = self._capacity_kw * (self._efficiency / 100) * hours
        return -round(production, 2)

    # Override
    def perform_health_check(self):
        if self._efficiency < 50:
            return "Bakım Gerekli: Paneller kirli"
        return "Enerji üretimi normal"

class SmartGasMeter(UtilityDevice):
    """
    Akıllı Doğalgaz Sayacı.
    Basınç, sıcaklık düzeltmesi ve kaçak tespiti yapar.
    """
    def __init__(self, device_id, location, gas_type="Natural Gas"):
        super().__init__(device_id, location, UtilityType.GAS)
        self._gas_type = gas_type
        self._pressure_mbar = 21.0  # Standart ev basıncı
        self._temperature_c = 15.0  # Standart sıcaklık
        self._valve_status = "OPEN"
        self._seismic_sensor_active = True  # Deprem sensörü

    # Gaz Tipi Property
    @property
    def gas_type(self):
        return self._gas_type

    @gas_type.setter
    def gas_type(self, value):
        valid_types = ["Natural Gas", "LPG", "Biogas"]
        if value not in valid_types:
            raise ValueError(f"Geçersiz gaz tipi. Beklenen: {valid_types}")
        self._gas_type = value

    # Basınç Property 
    @property
    def pressure_mbar(self):
        return self._pressure_mbar

    @pressure_mbar.setter
    def pressure_mbar(self, value):
        if value < 0:
            raise NegativeValueError(value, "Gaz Basıncı")
        # 300 mbar üzeri tehlikeli olacak şekilde
        if value > 300:
            self._valve_status = "CLOSED_AUTO"
            raise CriticalLevelError(value, 300)
        self._pressure_mbar = value

    # Sıcaklık Property 
    @property
    def temperature_c(self):
        return self._temperature_c

    @temperature_c.setter
    def temperature_c(self, value):
        # -50 ile +60 arası çalışma aralığı
        if value < -50 or value > 60:
            print(f"UYARI: {self.device_id} sıcaklık limitleri dışında: {value}C")
        self._temperature_c = value

    # Deprem Sensörü Kontrolü
    def trigger_seismic_shutdown(self):
        """Deprem anında gazı otomatik keser."""
        if self._seismic_sensor_active:
            self._valve_status = "CLOSED_SEISMIC"
            self.status = DeviceStatus.CRITICAL
            print(f"ACİL DURUM: {self.device_id} deprem algıladı, gaz kesildi!")
            return True
        return False

    # Abstract Override Tüketim Hesapla
    def calculate_consumption(self, hours):
        if "CLOSED" in self._valve_status or self.status == DeviceStatus.OFFLINE:
            return 0.0
        
        # İdeal Gaz Yasası benzeri simülasyon 
        # Basınç arttıkça yoğunluk artar tüketim kütlesel olarak artar
        pressure_factor = self._pressure_mbar / 21.0
        temp_factor = (273 + 15) / (273 + self._temperature_c)
        
        base_usage_m3 = 0.5 * hours # Saatte yarım metreküp
        corrected_usage = base_usage_m3 * pressure_factor * temp_factor
        
        return round(corrected_usage, 3)

    # Abstract Override Sağlık Kontrolü
    def perform_health_check(self):
        if self._valve_status == "CLOSED_SEISMIC":
            return "KRİTİK: Deprem Koruması Devrede"
        if self._pressure_mbar < 15:
            return "UYARI: Düşük Gaz Basıncı"
        if self._pressure_mbar > 25:
            return "UYARI: Yüksek Gaz Basıncı"
        return "Gaz sistemi normal"

class CityRegion:
    """
    Şehrin belirli bir bölgesini (Mahalle) temsil eder.
    Nüfus, abone sayısı ve o bölgedeki cihazları tutar.
    """
    def __init__(self, name, population, subscriber_count):
        self._name = name
        self._population = population
        self._subscriber_count = subscriber_count
        self._devices = [] # O bölgedeki tüm cihazlar
        self._solar_houses = 0 # Güneş enerjisi kullanan hane sayısı

    @property
    def name(self):
        return self._name

    @property
    def population(self):
        return self._population

    @property
    def subscriber_count(self):
        return self._subscriber_count
    
    @property
    def solar_houses(self):
        return self._solar_houses
    
    @solar_houses.setter
    def solar_houses(self, count):
        if count > self._subscriber_count:
            print("Hata: Güneş enerjili ev sayısı abone sayısını geçemez.")
        else:
            self._solar_houses = count

    def add_device(self, device):
        """Bölgeye yeni bir sayaç veya sensör ekler."""
        self._devices.append(device)

    def get_devices_by_type(self, utility_type):
        """Belirli bir tipteki (Elektrik, Su vb.) cihazları döndürür."""
        return [d for d in self._devices if d._utility_type == utility_type]

    def calculate_regional_stats(self):
        """
        Bölgenin anlık tüketim istatistiklerini hesaplar.
        """
        stats = {
            "total_electricity": 0.0,
            "total_water": 0.0,
            "total_gas": 0.0,
            "solar_savings": 0.0
        }
        
        for device in self._devices:
            # 24 saatlik tüketim baz alınır
            usage = device.calculate_consumption(24)
            
            # Tip kontrolü (Enum veya string karşılaştırması)
            u_type_name = device._utility_type.name
            
            if u_type_name == "ELECTRICITY":
                stats["total_electricity"] += usage
            elif u_type_name == "WATER":
                stats["total_water"] += usage
            elif u_type_name == "GAS":
                stats["total_gas"] += usage
            elif u_type_name == "SOLAR":
                # Solar negatif dönüyo bunu pozitife çevirip tasarruf ediyoıryz
                stats["solar_savings"] += abs(usage)
                
        return stats