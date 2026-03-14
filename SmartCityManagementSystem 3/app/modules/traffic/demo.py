from repository import TrafficRepository
from services import TrafficManager

def main():
    print("Sistem yükleniyor...")
    repo = TrafficRepository()
    manager = TrafficManager(repo)
    
    while True:
        print("\n" + "="*40)
        print("      AKILLI TRAFİK YÖNETİM PANELİ     ")
        print("="*40)
        print("1. [Konumlar] Konumları Listele")
        print("2. [Simülasyon] Bir Konumu Simüle Et")
        print("3. [Tarama] Genel Trafik Taraması Başlat ")
        print("4. [İstatistik] Detaylı Analiz Raporu")
        print("5. [Temizlik] Sistemi Geçmişini Temizle")
        print("6. [Çıkış] Kapat")
        
        secim = input("\nSeçiminiz (1-6): ")

        if secim == '1':
            manager.list_locations()
        
        elif secim == '2':
            manager.list_locations()
            try:
                loc_id = int(input("Simülasyon yapılacak Konum ID'sini girin: "))
                manager.run_live_simulation(loc_id)
                input("\n[Enter] Ana menüye dön...")
            except ValueError:
                print("Lütfen geçerli bir sayı girin!")
            
        elif secim == '3':
            manager.start_monitoring_cycle()
            input("\n[Enter] Ana menüye dön...")

        elif secim == '4':
            manager.generate_statistics_report()
            input("\n[Enter] Ana menüye dön...")
            
        elif secim == '5': 
            onay = input("Tüm geçmiş (Loglar ve Cezalar) silinecek. Emin misiniz? (E/H): ")
            if onay.lower() == 'e':
                manager.clear_system_history()
            else:
                print("İşlem iptal edildi.")
            input("\n[Enter] Ana menüye dön...")
            
        elif secim == '6':
            print("Sistem kapatılıyor...")
            break
        
        else:
            print("Geçersiz seçim!")

if __name__ == "__main__":
    main()