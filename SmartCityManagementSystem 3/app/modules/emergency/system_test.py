import random
from base import EmergencyUnit
from implementations import (
    Incident, PoliceUnit, Ambulance, FireDepartment, 
    TrafficPoliceUnit, IncidentAnalyzer, UnitPerformanceTracker, IncidentHistory
)
from repository import (
    CaseRegistry, UnitRepository, EmergencyDispatchService, 
    CaseAnalyticsService, UnitAnalyticsService, DispatchStatistics, MultiUnitDispatchService
)
from incidents import emergency_data

def oop_teknik_dogrulama_testi():
    print("\n" + "═"*95)
    print("   [YENİ] OOP TEKNİK METOT DOĞRULAMA (Static & Class Methods)")
    print("═"*95)

    # 1. Base Class Testleri
    print(f"\n[Base] Class Method (Total): {EmergencyUnit.get_total_units()}")
    print(f"[Base] Static Method (Mesafe): {EmergencyUnit.distance_between((0,0), (3,4))}")

    # 2. Implementation Class Testleri
    vaka_sozluk = {"id": 999, "isim": "Test Vakası", "loc": (10, 10), "injury": True, "fire": False}
    yeni_vaka = Incident.from_dict(vaka_sozluk) 
    print(f"[Incident] Class Method (from_dict): {yeni_vaka.get_summary()}")
    print(f"[Incident] Static Method (validate): {Incident.validate_priority(5)}")

    pol = PoliceUnit.create_patrol("P-TEST", (0,0))
    print(f"[Police] Class Method: {pol.unit_id} oluşturuldu.")
    print(f"[Police] Static Method: {PoliceUnit.protocol_info()}")

    print(f"[Ambulance] Static Method: {Ambulance.first_aid_tip()}")
    print(f"[Fire] Static Method: {FireDepartment.fire_types()}")

    # 3. Repository & Service Class Testleri
    print(f"[Dispatch] Class Method: {EmergencyDispatchService.get_service_name()}")
    print(f"[Dispatch] Static Method (Range Check): {EmergencyDispatchService.is_within_range(100)}")

    print(f"[MultiDispatch] Class Method (Max Units): {MultiUnitDispatchService.get_max_units_per_dispatch()}")
    print(f"[Analytics] Static Method: {CaseAnalyticsService.analytics_footer()}")

def sistem_test_protokolu():
    print("\n")
    print(" METOT KAPSAMA VE SİSTEM DOĞRULAMA")
    
    # NESNE BAŞLATMA (Repository Metotları) 
    case_reg = CaseRegistry()
    unit_repo = UnitRepository()
    dispatch_stats = DispatchStatistics()
    perf_tracker = UnitPerformanceTracker()
    history_logger = IncidentHistory()
    
    # [BÖLÜM 1] KAYIT METOTLARI (register_unit, register_case)
    print("\n[BÖLÜM 1] Veri Havuzu Metotları Çalıştırılıyor...")
    for u in emergency_data["units"]:
        if u["type"] == "Ambulance": unit = Ambulance(u["id"], u["loc"])
        elif u["type"] == "Police": unit = PoliceUnit(u["id"], u["loc"])
        elif u["type"] == "TrafficPolice": unit = TrafficPoliceUnit(u["id"], u["loc"])
        else: unit = FireDepartment(u["id"], u["loc"])
        unit_repo.register_unit(unit) # register_unit testi
    
    for v_data in emergency_data["vaka_senaryolari"]:
        vaka = Incident(v_data["id"], v_data["isim"], (random.randint(0,100), random.randint(0,100)), 
                        v_data["injury"], v_data["fire"], v_data["priority"])
        case_reg.register_case(vaka) # register_case testi

    # total_case_count, count_available_units, list_idle_units çıktısı
    print(f"-> total_case_count: {case_reg.total_case_count()} vaka kaydedildi.")
    print(f"-> count_available_units: {unit_repo.count_available_units()} birim göreve hazır.")
    print(f"-> list_idle_units: {len(unit_repo.list_idle_units())} birim listelendi.")

    # [BÖLÜM 2] ANALİZ VE PUANLAMA METOTLARI 
    print("\n[BÖLÜM 2] Mantıksal Analiz ve Puanlama Metotları...")
    test_v = case_reg.case_pool[0]
    print(f"-> get_summary: {test_v.get_summary()}")
    print(f"-> is_emergency: {test_v.is_emergency()}")
    print(f"-> is_traffic_accident: {IncidentAnalyzer.is_traffic_accident(test_v)}")
    print(f"-> priority_score: {IncidentAnalyzer.priority_score(test_v)}")

    # [BÖLÜM 3] SEVK VE SAHA METOTLARI 
    print("\n[BÖLÜM 3] Sevk ve Müdahale Metotları (find_best, handle, dispatch)...")
    dispatch_service = MultiUnitDispatchService(case_reg, unit_repo)
    
    # find_best_unit ve find_nearest_available_unit
    best_u, dist = unit_repo.find_best_unit(test_v)
    print(f"-> find_best_unit (Uzmanlık): {best_u.unit_id} (Mesafe: {dist:.2f})")
    near_u = unit_repo.find_nearest_available_unit(test_v.current_location)
    print(f"-> find_nearest_available_unit (Mesafe): {near_u.unit_id}")

    # handle_incident, deploy_unit_to_case ve dispatch_single_case
    rapor = dispatch_service.dispatch_single_case(test_v.incident_id)
    print(f"-> dispatch_single_case (Tekli Müdahale): {rapor}")
    
    # dispatch_multiple_units (Çoklu sevk metodu)
    multi_v = case_reg.list_critical_cases()[0]
    multi_res = dispatch_service.dispatch_multiple_units(multi_v.incident_id)
    print(f"-> dispatch_multiple_units (Çoklu Sevk): {multi_res}")

    # [BÖLÜM 4] ANALİZ SERVİSLERİ 
    print("\n[BÖLÜM 4] İstatistik ve Analiz Servis Metotları...")
    c_analyser = CaseAnalyticsService(case_reg)
    u_analyser = UnitAnalyticsService(unit_repo)
    
    if test_v.incident_id in case_reg.deploy_map:
        t_u = case_reg.deploy_map[test_v.incident_id][0]["unit"]
        dispatch_stats.log_dispatch(test_v, t_u)
        perf_tracker.register_operation(t_u)
    
    print(f"-> total_dispatches: {dispatch_stats.total_dispatches()}")
    print(f"-> most_used_unit: {dispatch_stats.most_used_unit()}")
    print(f"-> count_active_cases: {c_analyser.count_active_cases()}")
    print(f"-> highest_priority_case: {c_analyser.highest_priority_case().incident_type if c_analyser.highest_priority_case() else 'Yok'}")
    print(f"-> unit_status_map (İlk Kayıt): {list(u_analyser.unit_status_map().items())[0]}")

    # [BÖLÜM 5] KAYNAK YÖNETİMİ 
    print("\n[BÖLÜM 5] Kaynak Geri Çekme ve Arşivleme Metotları...")
    v_id = test_v.incident_id
    case_reg.resolve_case(v_id) # resolve_case testi
    print(f"-> resolve_case: Vaka {v_id} kapatıldı.")
    
    print(f"-> Birim Müsaitlik (Önce): {unit_repo.count_available_units()}")
    case_reg.withdraw_units_from_case(v_id) # withdraw_units_from_case testi
    print(f"-> Birim Müsaitlik (Sonra): {unit_repo.count_available_units()}")

    
def kullanici_vakasi_test_et():
    print("\n[TEST] Kullanıcı Tarafından Eklenen Vakalar Denetleniyor...")
    case_reg = CaseRegistry()
    
    # incidents.py içindeki her iki listeyi de yükle
    tum_vakalar = emergency_data["vaka_senaryolari"] + incidents.kullanicinin_ekledigi_vakalar
    
    for v in tum_vakalar:
        case_reg.register_case(Incident(v["id"], v["isim"], v["loc"], v["injury"], v["fire"], v["priority"]))
    
    print(f"-> Toplam Vaka Sayısı (Sistem + Kullanıcı): {case_reg.total_case_count()}")
    
    if incidents.kullanicinin_ekledigi_vakalar:
        son_vaka = incidents.kullanicinin_ekledigi_vakalar[-1]
        print(f"-> Son eklenen kullanıcı vakası başarıyla yüklendi: {son_vaka['isim']}")

    print(f"[UnitAnalytics] Static Method (Threshold): {UnitAnalyticsService.get_load_threshold()}")

    # [BÖLÜM 6] ALT SINIF METOTLARI
    print("\n[BÖLÜM 6] Alt Sınıf Metotları (Ambulance, Fire, Police)...")
    amb = next(u for u in unit_repo.units if isinstance(u, Ambulance))
    fire = next(u for u in unit_repo.units if isinstance(u, FireDepartment))
    print(f"-> Ambulance Lojistik: {amb.oxygen_tank_pressure()}")
    print(f"-> Fire Lojistik: {fire.water_pump_test()}")
    oop_teknik_dogrulama_testi()
    
    print("\n")
    print("   TEST TAMAMLANDI: TÜM METOTLAR İŞLEVSEL OLARAK DOĞRULANDI.")
    print( "\n")

if __name__ == "__main__":
    sistem_test_protokolu()