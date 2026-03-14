import time
import random
from models import UtilityDevice, SmartElectricMeter, SmartWaterMeter, SmartGasMeter, SolarPanel
from enums import DeviceStatus

def run_stress_test():
    print("\n" + "="*60)
    print("      AKILLI ŞEHİR ALTYAPI PERFORMANS TESTİ      ")
    print("      (Simülasyon Modu: Yüksek Veri Akışı)")
    print("="*60)
    
    hedef_sayi = 100
    cihazlar = []
    
    # --- 1. AŞAMA: VERİ HAZIRLIĞI ---
    print("\n[1/2] Veri Seti Hazırlanıyor...")
    
    for i in range(hedef_sayi):
        dev_id = f"DEV-{i:03d}"
        r = random.random()
        
        try:
            # Rastgele, bazen limit dışı cihazlar üret
            if r < 0.30: 
                # Elektrik: Bazen 260V üstü (tehlikeli)
                d = SmartElectricMeter(dev_id, "Test Bölge A", voltage=random.randint(180, 270))
            elif r < 0.60:
                # Su: pH dengesizliği simülasyonu
                d = SmartWaterMeter(dev_id, "Test Bölge B")
                d.ph_level = random.uniform(5.5, 9.5)
            else:
                # Gaz: Basınç testi (300 üstü patlar)
                d = SmartGasMeter(dev_id, "Test Bölge C")
                d.pressure_mbar = random.uniform(20, 320)
                
            cihazlar.append(d)
            
        except Exception:
            # Oluşturma aşamasında patlayan cihazları da listeye al ama 'CRITICAL' işaretle
            if 'd' in locals():
                d.status = DeviceStatus.CRITICAL
                cihazlar.append(d)
                
    print(f" -> {len(cihazlar)} adet akıllı cihaz belleğe yüklendi.")
    time.sleep(1)

    # --- 2. AŞAMA: SİSTEM TARAMASI ---
    print("\n[2/2] Sistem Fonksiyonları ve Sağlık Taraması Başlatıldı...")
    
    arizali_cihazlar = []  # Hataları burada biriktireceğiz
    uyari_cihazlar = []
    
    for i, cihaz in enumerate(cihazlar):
        # İşlem simülasyonu 
        time.sleep(0.02)
        
        sorun_var_mi = False
        hata_mesaji = ""
        
        try:
            # Tüketim Hesapla (Fonksiyon testi)
            cihaz.calculate_consumption(24)
            
            # Sağlık Kontrolü (Veri testi)
            saglik = cihaz.perform_health_check()
            
            # Analiz
            if cihaz.status == DeviceStatus.CRITICAL or "KRİTİK" in str(saglik):
                sorun_var_mi = True
                hata_mesaji = str(saglik)
                arizali_cihazlar.append((cihaz.device_id, cihaz._utility_type.name, hata_mesaji))
                
            elif "UYARI" in str(saglik):
                uyari_cihazlar.append((cihaz.device_id, str(saglik)))
                
        except Exception as e:
            arizali_cihazlar.append((cihaz.device_id, "Bilinmeyen", f"Yazılım Hatası: {e}"))

        # Her %20'de bir ekrana bilgi bas
        if (i + 1) % 20 == 0:
            yuzde = int(((i + 1) / hedef_sayi) * 100)
            print(f" -> Analiz ediliyor... %{yuzde} tamamlandı.")

    # --- 3. AŞAMA: SONUÇ RAPORU (TEMİZ ÇIKTI) ---
    time.sleep(0.5)
    print("\n" + "-"*60)
    print("                 TEST SONUÇ ÖZETİ")
    print("-" * 60)
    print(f" TOPLAM TARANAN  : {hedef_sayi}")
    print(f" BAŞARILI        : {hedef_sayi - len(arizali_cihazlar)}")
    print(f" KRİTİK ARIZA    : {len(arizali_cihazlar)}  <-- MÜDAHALE GEREKLİ")
    print(f" UYARI VEREN     : {len(uyari_cihazlar)}")
    print("-" * 60)

    # Sadece hata varsa detay göster
    if arizali_cihazlar:
        print("\n [!] KRİTİK ARIZA DETAY RAPORU")
        print(" ID           | TÜR          | SEBEP")
        print(" " + "-"*50)
        
        for cihaz_id, tur, sebep in arizali_cihazlar:
            # sadece ilk 10 hata
            print(f" {cihaz_id:<12} | {tur:<12} | {sebep}")
            
        print(" " + "-"*50)
        print(" -> İlgili birimlere otomatik iş emri oluşturuldu.")
    else:
        print("\n [OK] Sistem tamamen stabil. Hiçbir sorun bulunamadı.")
        
    print("="*60)

if __name__ == "__main__":
    run_stress_test()