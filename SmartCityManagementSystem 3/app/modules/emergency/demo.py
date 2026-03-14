from repository import CaseRegistry, UnitRepository, EmergencyDispatchService
from implementations import Incident, PoliceUnit, Ambulance, FireDepartment, TrafficPoliceUnit
from incidents import emergency_data
import random

case_reg = CaseRegistry()
unit_repo = UnitRepository()

for u_data in emergency_data["units"]:
    if u_data["type"] == "Ambulance": 
        unit = Ambulance(u_data["id"], u_data["loc"])
    elif u_data["type"] == "Police": 
        unit = PoliceUnit(u_data["id"], u_data["loc"])
    elif u_data["type"] == "TrafficPolice":
        unit = TrafficPoliceUnit(u_data["id"], u_data["loc"])
    else: 
        unit = FireDepartment(u_data["id"], u_data["loc"])
    unit_repo.register_unit(unit)

for v_data in emergency_data["vaka_senaryolari"]:
    vaka = Incident(
        incident_id=v_data["id"], 
        incident_type=v_data["isim"], 
        current_location=(random.randint(0,100), random.randint(0,100)), 
        has_injury=v_data["injury"], 
        has_fire=v_data["fire"], 
        priority_level=v_data["priority"]
    )
    case_reg.register_case(vaka)

dispatch = EmergencyDispatchService(case_reg, unit_repo)

def alt_menu_goster(birim_tipi):
    while True:
        print(f"\n--- {birim_tipi.upper()} ÖZEL TAKİP MENÜSÜ ---")
        print(" [1] Birimin Müdahale Ettiği AKTİF Vakalar")
        print(" [2] Birimin Müdahale Ettiği KAPALI Vakalar")
        print(" [3] Vaka Oluştur")
        print(" [4] Ana Menüye Dön")
        print(" [0] Çıkış")
        
        alt_secim = input("\nAlt Seçiminiz: ")
        
        ilgili_vakalar = []
        for v_id, units_info in case_reg.deploy_map.items():
            vaka = case_reg.find_case(v_id)
            for item in units_info:
                if item["unit"].unit_type == birim_tipi:
                    ilgili_vakalar.append(vaka)
        if alt_secim == "1":
            aktifler = [v for v in ilgili_vakalar if v.is_active]
            print(f"\n-- {birim_tipi} Aktif Dosyaları --")
            if not aktifler: print("Şu an aktif müdahale bulunmuyor.")
            for v in aktifler: print(f"-> {v.get_summary()} | {v.get_status()}")
        elif alt_secim == "2":
            kapalilar = [v for v in ilgili_vakalar if not v.is_active]
            print(f"\n-- {birim_tipi} Tamamlanmış Dosyalar --")
            if not kapalilar: print("Kayıtlı kapalı vaka yok.")
            for v in kapalilar: print(f"-> {v.get_summary()} | {v.get_status()}")
        
        elif alt_secim == "3":
            # YENİ VAKA KAYIT FORMU
            print("\n" + "-"*40 + "\n[ YENİ VAKA KAYIT FORMU ]")
            v_isim = input("Vaka Türü (Kaza, Yangın vb.): ")
            v_pri = int(input("Öncelik Seviyesi (1-5): "))
            v_inj = input("Yaralı var mı? (True/False): ").lower() == "true"
            v_fire = input("Yangın riski var mı? (True/False): ").lower() == "true"
            
            # Rastgele bir konum ve ID atıyoruz
            yeni_vaka_dict = {
                "id": random.randint(1000, 9999), 
                "isim": v_isim, 
                "priority": v_pri,
                "injury": v_inj, 
                "fire": v_fire, 
                "loc": (random.randint(0, 100), random.randint(0, 100))
            }
            
            # 1. incidents.py dosyasına fiziksel olarak kaydet (Saf Veri)
            from repository import kalici_vaka_kaydet
            kalici_vaka_kaydet(yeni_vaka_dict)
            
            # 2. Çalışan sisteme (CaseRegistry) nesne olarak ekle
            from implementations import Incident
            yeni_vaka_obj = Incident(
                yeni_vaka_dict["id"], 
                v_isim, 
                yeni_vaka_dict["loc"], 
                v_inj, 
                v_fire, 
                v_pri
            )
            case_reg.register_case(yeni_vaka_obj)
            
            print(f"\n[!] BAŞARILI: Vaka '{v_isim}' sisteme eklendi ve incidents.py dosyasına işlendi.")
            print(f"-> Vaka ID: {yeni_vaka_dict['id']} | Konum: {yeni_vaka_dict['loc']}")
        elif alt_secim == "4":
            break
        elif alt_secim == "0":
            exit()

while True:
    print("\n" "\n  ACİL DURUM YÖNETİM MERKEZİ\n" )
    print(" [1] Vaka Oluştur (Yeni İhbarı Sisteme Al)")
    print(" [2] Vakalar (Tüm Açık ve Kapalı Vakaları Listele)") 
    print(" [3] Ambulans Birimi Bilgileri")
    print(" [4] İtfaiye Birimi Bilgileri")
    print(" [5] Polis Birimi Bilgileri")
    print(" [0] Çıkış")
    
    secim = input("\nSeçiminiz: ")
    if secim == "1":
        islenmemis_vakalar = [c for c in case_reg.case_pool if c.incident_id not in case_reg.deploy_map]
        
        if not islenmemis_vakalar:
            print("[-] Sistemde işlenecek yeni ihbar kalmadı."); continue           
        vaka = random.choice(islenmemis_vakalar)
        print(f"\n[!] SİSTEME DÜŞEN YENİ İHBAR: {vaka.incident_type} \n") 
        detay = dispatch.dispatch_single_case(vaka.incident_id)
        print(f"[*] İşlem Detayı: {detay} \n")
        print(f"[√] Durum: {vaka.get_status()}")

    elif secim == "2": 
        print("\n" "\nSİSTEME ALINAN (MÜDAHALE EDİLEN) VAKALAR\n")
        
        islenen_vaka_idleri = case_reg.deploy_map.keys()
        
        if not islenen_vaka_idleri:
            print("[!] Henüz hiçbir vaka oluşturulmadı/işlenmedi.")
        else:
            for v_id in islenen_vaka_idleri:
                vaka = case_reg.find_case(v_id)
                status_icon = "🟢" if vaka.is_active else "🔴"
                print(f"{status_icon} {vaka.get_summary()} | {vaka.get_status()} \n")
                
            print(f"\nToplam İşlenen Vaka Sayısı: {len(islenen_vaka_idleri)}")
    
    elif secim in ["3", "4", "5"]:
        from implementations import Ambulance, FireDepartment, PoliceUnit, TrafficPoliceUnit
        tipler = {"3": "Ambulance", "4": "FireDepartment", "5": "Police", "6": "TrafficPolice"}
        secilen_tip = tipler[secim]
        
        print(f"\n--- {secilen_tip.upper()} BİRİM DURUM RAPORU --- \n")
        birimler = [u for u in unit_repo.units if u.unit_type == secilen_tip]
        if not birimler:
            print(f"Sistemde kayıtlı {secilen_tip} birimi bulunamadı.")
        else:
            for b in birimler:
                print(f"ID: {b.unit_id} | {b.report_status()}")
                if hasattr(b, 'weapon_safety_check'): print(f"   Güvenlik: {b.weapon_safety_check()}")
                if hasattr(b, 'road_control_count'): print(f"   Yol Kontrol Sayısı: {b.road_control_count}")
            
            alt_menu_goster(secilen_tip)

    elif secim == "0":
        print("Yönetim panelinden güvenli çıkış yapıldı.")
        break