import unittest
import os
import sys
import time

from models import Car, Bus, Motorcycle, Ambulance, Location, ViolationTicket
from repository import TrafficRepository
from implementations import AdaptiveTrafficLight, IntersectionSensor, SmartCamera
from light_states import RedLightState, GreenLightState, YellowLightState
from base import Vehicle

class TestTrafficSystem(unittest.TestCase):
    
    # Her testten önce çalışacak olan setup metodu
    def setUp(self):
        print("\n" + "-"*60) 
        time.sleep(1)
        self.loc = Location(1, "TestŞehri", "Merkez", "TestCaddesi")
        self.car = Car("34TEST34", 100, self.loc, "Car")
        self.repo = TrafficRepository()

    # --- BÖLÜM 1: MODEL TESTLERİ ---
    
    def test_01_vehicle_creation(self):
        """Araç nesnesi doğru oluşturuluyor mu?"""
        print(f"TEST BAŞLIYOR: Araç Oluşturma ({self.car.license_plate})")
        self.assertEqual(self.car.license_plate, "34TEST34")
        self.assertEqual(self.car.speed, 100)
        self.assertEqual(self.car.violation_count, 0)
        print(" -> Araç başarıyla oluşturuldu.")

    def test_02_speed_limits(self):
        """Hız sınırları (0-400 km/s) korunuyor mu?"""
        print("TEST BAŞLIYOR: Hız Sınırları Kontrolü")
        
        # Negatif Hız Testi
        print(" -> Negatif hız deneniyor (-50)...")
        self.car.speed = -50
        self.assertEqual(self.car.speed, 0) 
        
        # Aşırı Hız Testi
        print(" -> Aşırı hız deneniyor (500)...")
        self.car.speed = 500
        self.assertEqual(self.car.speed, 400) 
        print(" -> Hız sınırları güvenli.")

    def test_03_violation_ticket(self):
        """Ceza fişi hesaplamaları doğru mu?"""
        print("TEST BAŞLIYOR: Ceza Fişi Hesaplama")
        
        ticket = ViolationTicket.create_speeding_ticket("34TEST34", 120)
        print(f" -> Kesilen Ceza: {ticket.amount} TL (Sebep: {ticket.reason})")
        
        self.assertEqual(ticket.amount, 1500.0)
        self.assertIn("Hız Sınırı İhlali", ticket.reason)

    def test_04_polymorphism(self):
        """Farklı araç tipleri doğru çalışıyor mu?"""
        print("TEST BAŞLIYOR:(Otobüs ve Ambulans)")
        
        bus = Bus("06OTB06", 50, self.loc, "Bus")
        amb = Ambulance("112ACIL", 100, self.loc, "Ambulance")
        
        info_bus = bus.vehicle_info()
        info_amb = amb.vehicle_info()
        
        print(f" -> Otobüs Bilgisi: {info_bus.splitlines()[1]}") 
        self.assertIn("OTOBÜS", info_bus)
        
        print(f" -> Ambulans Bilgisi: {info_amb.splitlines()[1]}")
        self.assertIn("AMBULANS", info_amb)

    # --- BÖLÜM 2: REPOSITORY (VERİTABANI) TESTLERİ ---

    def test_05_repository_loading(self):
        """JSON dosyasından veriler yükleniyor mu?"""
        print("TEST BAŞLIYOR: Repository Veri Yükleme")
        
        vehicles = self.repo.get_all_vehicles()
        locations = self.repo.get_all_locations()
        
        print(f" -> Yüklenen Araç Sayısı: {len(vehicles)}")
        print(f" -> Yüklenen Konum Sayısı: {len(locations)}")
        
        self.assertTrue(len(vehicles) > 0, "Araç listesi boş olmamalı!")
        self.assertTrue(len(locations) > 0, "Konum listesi boş olmamalı!")

    def test_06_filter_by_location(self):
        """Konuma göre araç filtreleme çalışıyor mu?"""
        print("TEST BAŞLIYOR: Konum Bazlı Filtreleme")
        
        # ID 1 olan konumu aldık
        loc_1_vehicles = self.repo.get_vehicles_by_location(1)
        print(f" -> Konum ID 1'deki Araç Sayısı: {len(loc_1_vehicles)}")
        
        # Test için manuel bir araç ekleyip onu filtreledik
        temp_loc = Location(999, "Test", "Test", "Test")
        # Private değişkene erişim
        self.repo._TrafficRepository__locations[999] = temp_loc
        temp_car = Car("99TEST99", 50, temp_loc, "Car")
        self.repo._TrafficRepository__vehicles[9999] = temp_car
        
        filtered = self.repo.get_vehicles_by_location(999)
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0].license_plate, "99TEST99")
        print(" -> Filtreleme başarılı.")

    # --- BÖLÜM 3: MANTIK VE STATE PATTERN TESTLERİ ---

    def test_07_traffic_light_states(self):
        """Trafik ışığı renkleri sırayla değişiyor mu kontrolü"""
        print("TEST BAŞLIYOR: Trafik Işığı Durum Geçişleri")
        
        light = AdaptiveTrafficLight(1, self.loc, "active")
        
        # 1. Kırmızı
        current = light.get_current_color()
        print(f" -> Başlangıç Durumu: {current}")
        self.assertEqual(current, "KIRMIZI")
        self.assertIsInstance(light.current_state, RedLightState)
        
        # 2. Yeşil
        light.swich_state()
        current = light.get_current_color()
        print(f" -> 1. Geçiş Sonrası: {current}")
        self.assertEqual(current, "YEŞİL")
        self.assertIsInstance(light.current_state, GreenLightState)
        
        # 3. Sarı
        light.swich_state()
        current = light.get_current_color()
        print(f" -> 2. Geçiş Sonrası: {current}")
        self.assertEqual(current, "SARI")
        
        # 4. Tekrar Kırmızı
        light.swich_state()
        print(f" -> 3. Geçiş Sonrası: {current} (Döngü Tamamlandı)")
        self.assertIsInstance(light.current_state, RedLightState)

    def test_08_vehicle_reaction(self):
        """Araçlar ışığa doğru tepki veriyor mu?"""
        print("TEST BAŞLIYOR: Araç Tepki Mekanizması")
        
        # Kırmızı Işık Senaryosu 
        self.car.speed = 50
        action = self.car.react_to_light("KIRMIZI", remaining_time=1, total_time=10)
        print(f" -> Kırmızı Işık Tepkisi: {action} (Hız: {self.car.speed})")
        
        self.assertIn(action, ["STOP", "VIOLATION"])
        
        # Yeşil Işık Senaryosu
        action = self.car.react_to_light("YEŞİL", remaining_time=5, total_time=10)
        print(f" -> Yeşil Işık Tepkisi: {action}")
        self.assertIn(action, ["MOVE"])
        
    def test_09_weather_service_impact(self):
        """Hava durumunun sürüş riskine etkisini test eder"""
        print("TEST BAŞLIYOR: Hava Durumu Etkisi")
        from weather import WeatherService
        ws = WeatherService()
        
        # Güneşli Hava
        ws.current_weather = "Güneşli"

        ws.generate_random_weather() 
        ws._WeatherService__road_condition = "Kuru"
        
        print(f" -> Hava: {ws.current_weather}, Yol: {ws.road_condition}")
        self.assertEqual(ws.road_condition, "Kuru")
        
        # Karlı Hava 
        ws.current_weather = "Karlı"
        ws._WeatherService__update_conditions() 
        print(f" -> Hava: {ws.current_weather}, Yol: {ws.road_condition}")
        
        self.assertIn("Buzlu", ws.road_condition)
        self.assertTrue(ws.accident_risk > 10)

    def test_10_bus_passenger_logic(self):
        """Otobüs yolcu sayısı mantığını test eder."""
        print("TEST BAŞLIYOR: Otobüs Yolcu Kontrolü")
        bus = Bus("06BUS99", 40, self.loc, "Bus")
        
        # Yolcu sayısı rastgele atanıyor
        print(f" -> Yolcu Sayısı: {bus.pasenger_count}")
        self.assertIsInstance(bus.pasenger_count, int)
        self.assertTrue(10 <= bus.pasenger_count <= 50)

    def test_11_camera_violation_logic(self):
        """Kameranın ihlal tespit mantığını detaylı test eder."""
        print("TEST BAŞLIYOR: Kamera İhlal Mantığı")
        cam = SmartCamera(1, self.loc, "active", "red")
        
        # Senaryo 1:
        self.car.speed = 50
        is_violation = cam.is_red_light_violation("red", self.car)
        print(f" -> Kırmızı Işık + 50 km/s: İhlal mi? {is_violation}")
        self.assertTrue(is_violation)
        
        # Senaryo 2: 
        is_violation_green = cam.is_red_light_violation("green", self.car)
        print(f" -> Yeşil Işık + 50 km/s: İhlal mi? {is_violation_green}")
        self.assertFalse(is_violation_green)
        
        # Senaryo 3:
        self.car.speed = 0
        is_violation_stop = cam.is_red_light_violation("red", self.car)
        print(f" -> Kırmızı Işık + 0 km/s: İhlal mi? {is_violation_stop}")
        self.assertFalse(is_violation_stop)

    def test_12_traffic_light_timings(self):
        """Trafik ışığı sürelerini test eder."""
        print("TEST BAŞLIYOR: Işık Süreleri")
        light = AdaptiveTrafficLight(1, self.loc, "active")
        
        # Kırmızı süre kontrolü
        if light.get_current_color() != "KIRMIZI":
            light.swich_state() # Kırmızıya getir
            if light.get_current_color() != "KIRMIZI": light.swich_state()
            
        duration = light.get_duration()
        print(f" -> Kırmızı Işık Süresi: {duration}")
        self.assertEqual(duration, 10)
        
        # Sarı süre kontrolü
        light.swich_state() # Yeşil
        light.swich_state() # Sarı
        
        duration_yellow = light.get_duration()
        print(f" -> Sarı Işık Süresi: {duration_yellow}")
        self.assertEqual(duration_yellow, 3)

    def test_13_file_integrity(self):
        """Dosya yollarının doğruluğunu test eder."""
        print("TEST BAŞLIYOR: Dosya Yolu Kontrolü")
        import os
        
        # Cezalar dosyasının yolu repository'den bağımsız kontrol edilir
        current_dir = os.path.dirname(os.path.abspath(__file__))
        data_path = os.path.join(current_dir, 'data')
        
        print(f" -> Data Klasörü: {data_path}")
        self.assertTrue(os.path.exists(data_path))

if __name__ == '__main__':
    print("\n===========================================")
    print("  AKILLI TRAFİK SİSTEMİ - TEST MODÜLÜ ")
    print("===========================================")
    
    unittest.main()