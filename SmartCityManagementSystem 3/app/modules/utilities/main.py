import os
import time
import sys

from models import CityRegion, SmartElectricMeter, SmartWaterMeter, SmartGasMeter, SolarPanel
from services import FaultSimulationService, BillingService
from enums import TariffType, DeviceStatus

# Konsol temizleme fonksiyonu 
def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    print("=" * 60)
    print("      ÇORUM AKILLI ŞEHİR YÖNETİM SİSTEMİ    ")
    print("     Enerji & Su & Altyapı Denetim Modülü    ")
    print("=" * 60)

# Veri Hazırlama (Çorum'un 4 Bölgesi)
def initialize_data():
    regions = []
    
    # 1. Bölge: Bahçelievler (Mesken Ağırlıklı)
    r1 = CityRegion("Bahçelievler", population=45000, subscriber_count=12000)
    # Mesken tarifesi
    m1 = SmartElectricMeter("EL-BH-001", "Bahçelievler Sk. 1", voltage=220)
    m1.tariff = TariffType.RESIDENTIAL
    r1.add_device(m1)
    r1.add_device(SmartWaterMeter("SU-BH-001", "Bahçelievler Sk. 1"))
    r1.add_device(SmartGasMeter("GZ-BH-001", "Bahçelievler Sk. 1"))
    r1.solar_houses = 120
    regions.append(r1)

    # 2. Bölge: Buhara (Lüks ve Ticari Karışık)
    r2 = CityRegion("Buhara", population=30000, subscriber_count=9500)
    # Ticarethane tarifesi
    m2 = SmartElectricMeter("EL-BU-101", "Buhara AVM Yanı", voltage=230)
    m2.tariff = TariffType.COMMERCIAL 
    r2.add_device(m2)
    r2.add_device(SmartWaterMeter("SU-BU-101", "Buhara Cad. 5"))
    r2.add_device(SmartGasMeter("GZ-BU-101", "Buhara Cad. 5"))
    for i in range(8): 
        r2.add_device(SolarPanel(f"SOL-BU-{i}", "Buhara Çatı", capacity_kw=15))
    r2.solar_houses = 850
    regions.append(r2)

    # 3. Bölge: Ulukavak (Sanayi)
    r3 = CityRegion("Ulukavak", population=52000, subscriber_count=15000)
    # Sanayi tarifesi (Pahalı ve çok tüketim)
    m3 = SmartElectricMeter("EL-UL-500", "Ulukavak Sanayi", voltage=380)
    m3.tariff = TariffType.INDUSTRIAL
    r3.add_device(m3)
    r3.add_device(SmartGasMeter("GZ-UL-500", "Ulukavak"))
    regions.append(r3)

    # 4. Bölge: Gülabibey (Kamu ve Mesken)
    r4 = CityRegion("Gülabibey", population=60000, subscriber_count=18000)
    r4.add_device(SmartWaterMeter("SU-GL-200", "Kapilıkaya"))
    # Kamu tarifesi
    m4 = SmartElectricMeter("EL-GL-200", "Hastane Bölgesi", voltage=220)
    m4.tariff = TariffType.GOVERNMENT
    r4.add_device(m4)
    regions.append(r4)

    return regions

# --- MENÜ FONKSİYONLARI ---

def show_utility_details(region, utility_type):
    """Fatura ve kullanım detaylarını gösterir."""
    clear_screen()
    print_header()
    print(f"BÖLGE: {region.name} | HİZMET: {utility_type}")
    print("-" * 60)
    
    # İstatistikleri çek
    stats = region.calculate_regional_stats()
    
    if utility_type == "ELEKTRİK":
        usage = stats["total_electricity"]
        # Birim fiyat (Ortalama)
        cost = usage * 1.8 
        print(f" [INFO] Toplam Abone: {region.subscriber_count}")
        print(f" [INFO] Günlük Toplam Tüketim: {usage:.2f} kWh") # .2f ile 0.00'ı önlüyoruz
        print(f" [INFO] Tahmini Toplam Ciro: {cost:.2f} TL")
        print(f" [INFO] Güneş Enerjisi Katkısı: -{stats['solar_savings']:.2f} kWh")
        net_usage = usage - stats['solar_savings']
        print(f" [SONUÇ] Şebekeden Çekilen Net: {net_usage:.2f} kWh")
        
    elif utility_type == "SU":
        usage = stats["total_water"]
        cost = usage * 12.5 # Su birim fiyatı
        print(f" [INFO] Toplam Abone: {region.subscriber_count}")
        print(f" [INFO] Günlük Su Tüketimi: {usage:.2f} m3")
        print(f" [INFO] Ortalama pH Değeri: 7.2 (Stabil)")
        print(f" [SONUÇ] Tahmini Su Geliri: {cost:.2f} TL")
        
    elif utility_type == "DOĞALGAZ":
        usage = stats["total_gas"]
        cost = usage * 5.8 
        print(f" [INFO] Gaz Aboneleri: {int(region.subscriber_count * 0.8)}") # %80 gaz var varsayımı
        print(f" [INFO] Tüketim: {usage:.2f} m3")
        print(f" [INFO] Hat Basıncı: 21.0 mbar (Normal)")
        print(f" [SONUÇ] Tahmini Gaz Geliri: {cost:.2f} TL")

    print("\n[0] Geri Dön")
    input("Seçiminiz: ")

def region_menu(region):
    """Bölge içi alt menü"""
    while True:
        clear_screen()
        print_header()
        print(f"BÖLGE YÖNETİMİ: {region.name.upper()}")
        print(f"Nüfus: {region.population} | Abone: {region.subscriber_count}")
        print("-" * 60)
        print("1. Elektrik İstatistikleri ve Fatura")
        print("2. Su Yönetimi ve Kalite")
        print("3. Doğalgaz Tüketimi")
        print("4. Güneş Enerjisi Durumu")
        print("0. Ana Menüye Dön")
        print("-" * 60)
        
        choice = input("Seçiminiz: ")
        
        if choice == '1':
            show_utility_details(region, "ELEKTRİK")
        elif choice == '2':
            show_utility_details(region, "SU")
        elif choice == '3':
            show_utility_details(region, "DOĞALGAZ")
        elif choice == '4':
            clear_screen()
            print(f"--- {region.name} Güneş Enerjisi Raporu ---")
            print(f"Solar Sistem Kurulu Hane: {region.solar_houses}")
            print(f"Günlük Tasarruf: {region.calculate_regional_stats()['solar_savings']:.2f} kWh")
            input("\nDevam etmek için Enter'a basın...")
        elif choice == '0':
            break

def fault_simulation_menu(regions):
    """Arıza Simülasyon Merkezi (55 Tuşu) - GÜNCELLENMİŞ VERSİYON"""
    while True:
        clear_screen()
        print("ARIZA YÖNETİM VE SİMÜLASYON MERKEZİ")
        print("=" * 60)
        print("Bütün kayıtlar 'fault_logs_secure.txt' a kaydedilir")
        print("-" * 60)
        print("1. Tüm Şehri Tara")
        print("2. Doğalgaz Kaçak Testi Başlat")
        print("3. Trafo Yüklenme Testi")
        print("4. Su Şebekesi Basınç/Patlak Testi")
        print("5. Geçmiş Arıza Raporlarını Oku")
        print("0. Ana Menüye Dön")
        
        choice = input("\nKomut: ")
        
        if choice == '0':
            break
            
        elif choice == '1':
            print("\n--- Şehir Taraması Başlatılıyor ---")
            for reg in regions:
                time.sleep(0.5) 
                print(f"\n[Analiz] {reg.name} taranıyor...", end="")
                
                # Simülasyonu çalıştır
                events = FaultSimulationService.simulate_random_events(reg)
                
                if not events:
                    print(f" -> [TEMİZ]")
                else:
                    print(f" -> [UYARI!]")
                    # Artık 3 değişkeni döngüye sokuyor fault, severity, action
                    for fault, severity, action in events:

                        print(f"    -> [{severity}] {fault}")
                        print(f"       Müdahale: {action}")
                        time.sleep(0.3) 
            
            input("\nTamamlamak için Enter...")

        elif choice == '2':
            # Doğalgaz Testi
            print("\n[TEST] Doğalgaz Vanaları ve Sensörleri Kontrol Ediliyor...")
            time.sleep(1) 
            print(" -> Sensörler pingleniyor...")
            time.sleep(1)
            FaultSimulationService.log_fault_to_file("GENEL", "Manuel Gaz Testi", "DÜŞÜK", "Test Başarılı - Kaçak Yok")
            print("\nSONUÇ: Tüm bölgelerdeki gaz basıncı 21 mbar seviyesinde stabil.")
            print("LOG: Test sonucu veritabanına işlendi.")
            input("\nDevam etmek için Enter...")

        elif choice == '3':
            print("\n[TEST] Şehir Trafoları Yük Testine Tabi Tutuluyor...")
            time.sleep(1)
            print(" -> YEDAŞ Scada sistemine bağlanılıyor...")
            time.sleep(1)
            
            import random
            if random.random() < 0.2:
                print("\nUYARI: Ulukavak Sanayi Trafosu %95 Yükte Çalışıyor!")
                FaultSimulationService.log_fault_to_file("Ulukavak", "Trafo Aşırı Yük", "ORTA", "Fanlar devreye alındı")
            else:
                print("\nSONUÇ: Tüm trafolar nominal sıcaklık ve yük değerlerinde.")
                FaultSimulationService.log_fault_to_file("GENEL", "Trafo Yük Testi", "DÜŞÜK", "Stabil")
            
            input("\nDevam etmek için Enter...")

        elif choice == '4':
            print("\n[TEST] Ana Su İsale Hatları Basınç Testi...")
            time.sleep(1)
            print(" -> Hidrolik basınç sensörleri okunuyor...")
            time.sleep(1)
            
            print("\nSONUÇ: Hatlarda patlak tespit edilmedi. Basınç 4.0 Bar.")
            FaultSimulationService.log_fault_to_file("GENEL", "Su Basınç Testi", "DÜŞÜK", "Normal")
            input("\nDevam etmek için Enter...")
            
        elif choice == '5':
            clear_screen()
            history = FaultSimulationService.read_fault_history()
            print(history)
            input("\nMenüye dönmek için Enter...")
        
        else:
            print("\nHatalı tuşlama yaptınız!")
            time.sleep(1)


def report_issue_menu(regions):
    """Kullanıcının manuel arıza bildirdiği menü."""
    clear_screen()
    print("! VATANDAŞ ALTYAPI İHBAR HATTI !")
    print("=" * 60)
    print("Lütfen sorunun yaşandığı bölgeyi seçiniz:")
    
    for i, reg in enumerate(regions, 1):
        print(f"{i}. {reg.name}")
    
    try:
        reg_idx = int(input("\nBölge Seçimi: ")) - 1
        if not (0 <= reg_idx < len(regions)):
            print("Hatalı bölge.")
            time.sleep(1)
            return

        selected_region = regions[reg_idx]
        
        print("\nSorun Türü Nedir?")
        print("1. Elektrik Kesintisi / Kablo Kopması")
        print("2. Su Patlağı / Çamurlu Su")
        print("3. Gaz Kokusu / Kutuda Hasar")
        print("4. Sokak Aydınlatması Arızası")
        print("5. Diğer")
        
        issue_type = input("Seçiminiz: ")
        desc = input("Kısa açıklama giriniz: ")
        
        # İhbarı Logla
        FaultSimulationService.log_fault_to_file(
            selected_region.name, 
            f"VATANDAŞ İHBARI (Tip {issue_type})", 
            "BİLİNMİYOR", 
            f"Açıklama: {desc} -> Ekip Yönlendirildi."
        )
        
        print("\n[ONAY] İhbarınız başarıyla kaydedildi. Ekiplerimiz yönlendiriliyor.")
        time.sleep(2)
        
    except ValueError:
        print("Hatalı giriş!")
        time.sleep(1)

def show_government_revenue(regions):
    """Devletin toplam tahmini kazancını hesaplar."""
    clear_screen()
    print("$$$ DEVLET HAZİNESİ VE GELİR RAPORU $$$")
    print("=" * 60)
    
    total_revenue = 0.0
    
    for reg in regions:
        stats = reg.calculate_regional_stats()
        
        # Fiyat
        # Elektrik: Mesken 3 TL, Sanayi 5 TL 
        # Su: 20 TL m3
        # Gaz: 10 TL m3
        
        elec_income = stats["total_electricity"] * 4.0
        water_income = stats["total_water"] * 20.0
        gas_income = stats["total_gas"] * 10.0
        
        reg_total = elec_income + water_income + gas_income
        total_revenue += reg_total
        
        print(f"BÖLGE: {reg.name:<15} | Gelir: {reg_total:,.2f} TL")
    
    print("-" * 60)
    print(f"TOPLAM TAHMİNİ GÜNLÜK GELİR: {total_revenue:,.2f} TL")
    print("=" * 60)
    input("\nMenüye dönmek için Enter...")

def main_menu():
    """Ana Menü Döngüsü"""
    # Verileri yükle
    city_regions = initialize_data()
    
    while True:
        clear_screen()
        print_header()
        print("Lütfen İşlem Yapmak İstediğiniz Bölgeyi Seçin:")
        print("-" * 60)
        
        # Dinamik olarak bölgeleri yazdır
        for i, region in enumerate(city_regions, 1):
            print(f"{i}. {region.name} Bölgesi (Nüfus: {region.population})")
        
        print("-" * 60)
        print("6. Vatandaş İhbar Girişi (Data Entry)")
        print("7. Devlet Toplam Gelir Raporu")
        print("55. Arıza Simülasyon ve Müdahale Merkezi (ADM)")
        print("0.  Çıkış")
        print("=" * 60)
        
        choice = input("Seçiminiz: ")
        
        # Dinamik seçim (1, 2, 3, 4...)
        if choice.isdigit():
            idx = int(choice)
            if 1 <= idx <= len(city_regions):
                region_menu(city_regions[idx-1])
                continue
            elif idx == 6:
                report_issue_menu(city_regions)
                continue
            elif idx == 7:
                show_government_revenue(city_regions)
                continue
            elif idx == 55:
                fault_simulation_menu(city_regions)
                continue
            elif idx == 0:
                print("Sistem kapatılıyor... İyi günler.")
                break
        
        print("Hatalı seçim! Lütfen tekrar deneyin.")
        time.sleep(1)

if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\nÇıkış yapıldı.")