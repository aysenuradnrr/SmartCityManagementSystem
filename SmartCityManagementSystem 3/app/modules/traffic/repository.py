import json
import os
from models import Car, Bus, Motorcycle, Ambulance, Location
from implementations import SmartCamera, AdaptiveTrafficLight, IntersectionSensor

class TrafficRepository:
    def __init__(self):
        self.__locations = {}
        self.__vehicles = {}
        self.__elements = {}
        
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.json_file_path = os.path.join(current_dir, 'data', self.data_file())
        
        self.__load_data_from_json()
        self.__create_camera()
        
    @classmethod
    def data_file(cls):
        return "traffic_data.json"

    @staticmethod
    def check_file_exists(path):
        return os.path.exists(path)
    
    
    def __load_data_from_json(self):
        if not self.check_file_exists(self.json_file_path):
            print(f"[HATA] Veri dosyası bulunamadı: {self.json_file_path}")
            return

        try:
            with open(self.json_file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                
            print("\n[VERİTABANI] Konumlar yükleniyor...")
            for loc_data in data.get("locations", []):
                new_loc = Location.from_dict(loc_data)
                
                self.__locations[loc_data['id']] = new_loc

            print("[VERİTABANI] Araçlar yükleniyor...")
            for v_data in data.get("vehicles", []):
                loc_obj = self.__locations.get(v_data['location_id'])
                
                if loc_obj:
                    if v_data['type'] == "Bus":
                        vehicle = Bus.create(v_data['plate'], loc_obj, v_data['speed'])
                    elif v_data['type'] == "Motorcycle":
                        vehicle = Motorcycle.create(v_data['plate'], loc_obj, v_data['speed'])
                    elif v_data['type'] == "Ambulance":
                        vehicle = Ambulance.create(v_data['plate'], loc_obj, v_data['speed'])
                    else:
                        vehicle = Car.create(v_data['plate'], loc_obj, v_data['speed'])
                    
                    self.__vehicles[v_data['id']] = vehicle
            
            print(f"[BİLGİ] {len(self.__locations)} Konum ve {len(self.__vehicles)} Araç başarıyla yüklendi.")

        except Exception as e:
            print(f"[HATA] Veri okuma hatası: {e}")


    def __create_camera(self):
        element_id = 1

        for loc_id, loc_object in self.__locations.items():
            self.__elements[element_id] = IntersectionSensor(element_id, loc_object, "active")
            element_id += 1
            self.__elements[element_id] = AdaptiveTrafficLight(element_id, loc_object, "green")
            element_id += 1
            self.__elements[element_id] = SmartCamera(element_id, loc_object, "active", "red")
            element_id += 1

            print(f"[LOG] {loc_object.location_info()} konumuna cihazlar kuruldu.")
    

    def get_all_vehicles(self):
        return list(self.__vehicles.values())
    
    def get_all_elements(self):
        return list(self.__elements.values())
    
    def get_all_locations(self):
        return list(self.__locations.values())
    
    def get_location_by_id(self, loc_id):
        return self.__locations.get(loc_id)

    def get_vehicles_by_location(self, location_id):
        result = []
        for vehicle in self.__vehicles.values():
            if vehicle.location.id == location_id: 
                result.append(vehicle)
        return result
    
    def get_devices_by_location(self, loc_id):
        result = []
        for device in self.__elements.values():
            device_loc = device.get_location()
            if device_loc.id == loc_id:
                result.append(device)
        return result
    
