# ceza kesme ışık yak a işlemleri burada gerçekleştirilecek
import os
import time
import random
import select
import sys
from weather import WeatherService
from datetime import datetime
from models import ViolationTicket
from implementations import SmartCamera, AdaptiveTrafficLight, IntersectionSensor

# Sistemdeki olayları (Info, Warning, Error) tarih damgasıyla birlikte 'system.log' dosyasına kaydeden sınıf.
class Logger:
    def __init__(self):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        data_dir = os.path.join(current_dir, 'data')
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
            
        self.log_file = os.path.join(data_dir, 'system.log')

    def log(self, level, message):
        formatted_message = Logger.format_line(level, message)
        
        print(f"[{level}] {message}")
        
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(formatted_message + "\n")
        except Exception as e:
            print(f"Loglama hatası: {e}")

    def info(self, message):
        self.log("BİLGİ", message)

    def warning(self, message):
        self.log("UYARI", message)

    def error(self, message):
        self.log("HATA", message)
        
    def system(self, message):
        self.log("SİSTEM", message)
    
    # Log satırını standart bir formata sokar.
    @staticmethod
    def format_line(level, message, timestamp=None):
        if timestamp is None:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return f"[{timestamp}] [{level}] {message}"

    @classmethod
    def default(cls):
        return cls()
       
  
        
# Trafik yönetim servisi        
class TrafficManager:
    def __init__(self, repo):
        self.repo = repo
        self.weather_service = WeatherService()
        self.logger = Logger()

    # Trafik ışıklarının konumlarını listeler
    def list_locations(self):
        locations = self.repo.get_all_locations()
        print("\n  --- ŞEHİRDEKİ KONUMLAR ---")
        for loc in locations:
            print(f"ID: {loc.id} | Adres: {loc.location_info()}")
        print("-------------------------------")


    # Konuma göre trafik ışığı simülasyonu çalıştırır
    def run_live_simulation(self, location_id):
        location = self.repo.get_location_by_id(location_id)
        if not location:
            self.logger.error("Konum bulunamadı!")
            return

        self.weather_service.generate_random_weather()
        
        vehicles = self.repo.get_vehicles_by_location(location_id)
        devices = self.repo.get_devices_by_location(location_id)
        
        traffic_light = next((d for d in devices if isinstance(d, AdaptiveTrafficLight)), None)
        camera = next((d for d in devices if isinstance(d, SmartCamera)), None)

        if not traffic_light:
            self.logger.error("Bu konumda trafik ışığı yok.")
            return

        print("\n" + "="*50)
        self.logger.system(f"CANLI SİMÜLASYON BAŞLATILDI: {location.location_info()}")
        print(self.weather_service.get_weather_report())
        print("="*50)
        print("Çıkmak için 's' yazıp ENTER tuşuna basın.")
        time.sleep(2)

        ignored_vehicles = set()
        
        emoji_map = {
            "KIRMIZI": "🔴",
            "SARI": "🟡",
            "YEŞİL": "🟢",
            "BAKIM": "⚠️"
        }

        try:
            simulation_running = True
            while simulation_running:
                
                color_name = traffic_light.get_current_color()
                duration = traffic_light.get_duration() 
                light_emoji = emoji_map.get(color_name) 

                if camera:
                    camera.trafic_light_status = "red" if color_name == "KIRMIZI" else "green"

                for sec in range(duration, 0, -1):
                    
                    if sys.stdin in select.select([sys.stdin], [], [], 0)[0]:
                        line = sys.stdin.readline()
                        if 's' in line.lower():
                            print("\n's' tuşuna basıldı. Simülasyon durduruluyor...")
                            simulation_running = False
                            break
                    
                    print(f"\n{light_emoji} IŞIK: {color_name} |  {sec} sn |   Yol: {self.weather_service.road_condition}")
                    print("-" * 60)
                    
                    violation_count_this_turn = 0
                    
                    for v in vehicles:
                        if v.license_plate in ignored_vehicles: continue
                        
                        action = v.react_to_light(color_name, sec, duration)
                        
                        if action == "VIOLATION":
                            violation_count_this_turn += 1
                            print(f"[İHLAL] {v.license_plate} ({v.vehicle_type}) Kırmızıda geçti! Hız: {v.speed} km/s")
                            
                            if camera and self.weather_service.check_camera_efficiency():
                                self.logger.warning(f"İHLAL TESPİTİ: {v.license_plate}")
                                ticket = ViolationTicket.create_red_light_ticket(v.license_plate, v.speed)
                                self._issue_ticket(v, ticket)
                                ignored_vehicles.add(v.license_plate)
                                print(f"     -->  CEZA KESİLDİ ({ticket.amount} TL)")
                            else:
                                self.logger.warning(f"Hava Koşulları uyarısı: Kötü hava koşulları nedeniyle plakayı okuyamadı.")
                                print(f"     -->  Kamera hava koşulları nedeniyle plakayı okuyamadı!")

                        elif action == "STALL" and color_name == "YEŞİL":
                             print(f"   [GECİKME] {v.license_plate} yeşil yandığı halde hareket etmedi.")

                        if (action == "VIOLATION" or action == "MOVE") and self.weather_service.road_condition != "Kuru":
                             if random.randint(1,100) < 2:
                                 self.logger.warning(f"KAZA OLAYI: {v.license_plate} kaygan zeminde kaza yaptı.")
                                 print(f"  [KAZA] {v.license_plate} kaygan yolda kaza yaptı!")
                                 v.speed = 0

                    if violation_count_this_turn == 0:
                        print("  (Trafik akışı normal, ihlal yok...)")

                    time.sleep(1)
                
                if not simulation_running: break
                
                traffic_light.swich_state()
                print("\n>>>  IŞIK RENGİ DEĞİŞİYOR... <<<")
                time.sleep(1)

        except KeyboardInterrupt:
            self.logger.error("\n Simülasyon zorla durduruldu.")
        
        self.logger.system("Simülasyon sonlandırıldı.")
        print("\n=== Simülasyon Bitti ===")


    # Trafik de araçları izleme döngüsünü başlatır
    def start_monitoring_cycle(self):
        print("\n" + "="*50)
        self.logger.system("GENEL TRAFİK RADAR TARAMASI BAŞLATILDI")
        print("="*50)
        print("(i)  Çıkmak için 's' yazıp ENTER tuşuna basın.\n")
        time.sleep(1)

        try:
            monitoring = True
            while monitoring:
                if sys.stdin in select.select([sys.stdin], [], [], 0)[0]:
                    line = sys.stdin.readline()
                    if 's' in line.lower():
                        print("\nRadar taraması durduruldu.")
                        monitoring = False
                        break

                all_vehicles = self.repo.get_all_vehicles()
                
                violation_count = 0
                
                for v in all_vehicles:
                    risk_factor = random.randint(1, 100)
                    
                    if risk_factor <= 1:
                        new_speed = random.randint(115, 160)
                    elif risk_factor <= 80:
                        new_speed = random.randint(80, 110)
                    else:
                        new_speed = random.randint(30, 70)
                        
                    v.speed = new_speed

                    if new_speed > 120:
                        violation_count += 1
                    
                        if self.weather_service.check_camera_efficiency():
                            print(f"\n[RADAR TESPİTİ] {v.license_plate} aşırı hızla geçiyor! ({new_speed} km/s)")
                            
                            ticket = ViolationTicket.create_speeding_ticket(v.license_plate, new_speed)
                            self._issue_ticket(v, ticket)
                            
                            print(f"   -->  {ticket.amount} TL Ceza kesildi ve sisteme işlendi.\n")
                        else:
                            self.logger.warning(f"Hava Koşulları uyarısı: Kötü hava koşulları nedeniyle plakayı okuyamadı.")
                            pass 

                if violation_count == 0:
                    sys.stdout.write(".") # Yan yana nokta koyar
                    sys.stdout.flush()
                
                time.sleep(1)

        except KeyboardInterrupt:
            print("\nRadar zorla durduruldu.")
        
        print("\n=== Tarama Tamamlandı ===")



    def optimize_traffic_lights(self):
        self.logger.system("\nTrafik ışıkları optimize ediliyor...")
        
        devices = self.repo.get_all_elements()
        
        for device in devices:
            if "AdaptiveTrafficLight" in str(type(device)):
                new_status = device.process()
                print(f" -> Işık ID {device.get_id()} ({device.get_status}): {new_status}")
     
     
                
    def generate_statistics_report(self):
        print("\n" + "="*40)
        self.logger.system("DETAYLI İSTATİSTİK RAPORU HAZIRLANIYOR...")
        print("="*40)
        
        vehicles = self.repo.get_all_vehicles()
        
        if vehicles:
            most_violated = max(vehicles, key=lambda v: v.violation_count)
            if most_violated.violation_count > 0:
                print(f" EN SUÇLU ARAÇ      : {most_violated.license_plate}")
                print(f"   - Toplam İhlal     : {most_violated.violation_count} adet")
                print(f"   - Şu Anki Konumu   : {most_violated.location.location_info()}")
            else:
                print(" EN SUÇLU ARAÇ      : (Henüz hiç kural ihlali yapılmadı)")
        
        location_risks = {}
        for v in vehicles:
            loc_name = v.location.location_info()
            if loc_name not in location_risks:
                location_risks[loc_name] = 0
            location_risks[loc_name] += v.violation_count
            
        if location_risks:
            most_dangerous_loc = max(location_risks, key=location_risks.get)
            total_risk = location_risks[most_dangerous_loc]
            if total_risk > 0:
                print(f" EN TEHLİKELİ CADDE : {most_dangerous_loc}")
                print(f"   - Risk Skoru       : {total_risk} (Bölgedeki araçların toplam ihlali)")
            else:
                print(" EN TEHLİKELİ CADDE : (Tüm caddeler şu an güvenli)")

        total_revenue = 0.0
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            file_path = os.path.join(current_dir,'data', 'cezalar.txt')
            
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        parts = line.split('|')
                        if len(parts) >= 4:
                            amount_str = parts[3].strip().replace(' TL', '')
                            try:
                                total_revenue += float(amount_str)
                            except ValueError:
                                pass
            print(f" TOPLAM HASILAT     : {total_revenue} TL")
            
        except Exception as e:
            self.logger.error(f"Hasılat hesaplanırken hata: {e}")

        print("="*40 + "\n")
       
       
    # Sistem geçmişindeki log ve ceza dosyalarını siler    
    def clear_system_history(self):
        print("\n" + "="*40)
        self.logger.warning("SİSTEM GEÇMİŞİ SİLİNİYOR...")
        print("="*40)
        
        files_to_delete = ['system.log', 'cezalar.txt']
        current_dir = os.path.dirname(os.path.abspath(__file__))
        data_dir = os.path.join(current_dir, 'data')
        
        for file_name in files_to_delete:
            file_path = os.path.join(data_dir, file_name)
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                    print(f"SİLİNDİ: {file_name}")
                except Exception as e:
                    print(f"SİLİNEMEDİ: {file_name} -> {e}")
            else:
                print(f"BULUNAMADI: {file_name} (Zaten temiz)")
        
        self.logger.info("Tüm geçmiş temizlendi. Sistem sıfırlandı.")
        print("="*40 + "\n")


    # Ceza kesme işlemi yapar
    def _issue_ticket(self, vehicle, ticket):
        vehicle.increment_violation()
        self.__save_ticket_to_file(ticket)
        self.logger.info(f"CEZA İŞLENDİ: {vehicle.license_plate} - {ticket.reason} ({ticket.amount} TL)")
    
    
    # Ceza bilgilerini dosyaya kaydeder    
    def __save_ticket_to_file(self, ticket):
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            data_dir = os.path.join(current_dir, 'data')
            if not os.path.exists(data_dir):
                os.makedirs(data_dir)
                
            file_path = os.path.join(data_dir, 'cezalar.txt')
            
            with open(file_path, 'a', encoding='utf-8') as f:
                log_line = f"{ticket.date} | {ticket.license_plate} | {ticket.reason} | {ticket.amount} TL\n"
                f.write(log_line)
                
            
        except Exception as e:
            self.logger.error(f"Ceza dosyaya yazılamadı: {e}")
            
    @staticmethod
    def is_valid_location_id(location_id):
        return isinstance(location_id, int) and location_id > 0

    @classmethod
    def create(cls, repo):
        return cls(repo)
