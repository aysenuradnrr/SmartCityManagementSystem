from abc import ABC, abstractmethod
import random
# Trafik Elemanı Sınıfı
class TrafficElement(ABC):
    def __init__(self, id, location, status):
        self.__id = id
        self.__location = location
        self.__status = status

    @property
    def get_status(self):
        return self.__status
    @get_status.setter
    def set_status(self, status):
        self.__status = status

    def get_id(self):
        return self.__id
    
    def get_location(self):
        return self.__location
    
    @staticmethod
    def is_active(status):
        return status == "active"

    @classmethod
    def allowed_statuses(cls):
        return {"active", "passive"}

    @abstractmethod
    def process(self):
        pass


# Trafik Işığı Durumu Sınıfı
class TrafficLightState(ABC):
    @property
    @abstractmethod
    def color_code(self):
        pass
    
    @property
    @abstractmethod
    def duration(self):
        pass

    @abstractmethod
    def next_state(self):
        pass

    @staticmethod
    def is_valid_color_code(code):
        return code in {"KIRMIZI", "SARI", "YEŞİL"}

    @classmethod
    def default_duration_map(cls):
        return {"KIRMIZI": 10, "YEŞİL": 10, "SARI": 3}


# Araç Sınıfı
class Vehicle(ABC):
    def __init__(self, license_plate, speed, location, vehicle_type):
        self.__license_plate = license_plate
        self.__speed = speed
        self.__location = location
        self.__vehicle_type = vehicle_type
        self.violation_count = 0
    
    @property
    def license_plate(self):
        return self.__license_plate
    
    @property
    def vehicle_type(self):
        return self.__vehicle_type
    
    @property
    def speed(self):
        return self.__speed
    @speed.setter
    def speed(self, speed):
        if speed < 0:
            print("Hız negatif olamaz!")
            self.__speed = 0
        elif speed > 400:
            print("Hız 400 km/s'den yüksek olamaz!")
            self.__speed = 400
        else:
            self.__speed = speed
        
    @property
    def location(self):
        return self.__location
    @location.setter
    def location(self, location):
        self.__location = location    
        
        
    def react_to_light(self, light_color, remaining_time, total_time):
        self.random_behavior() 
        
        base_risk = 5
        if self.vehicle_type == "Motorcycle":
            base_risk = 15
        elif self.vehicle_type == "Bus":
            base_risk = 2 
        elif self.vehicle_type == "Ambulance":
            return "EMERGENCY" if self.speed > 80 else "MOVE"

        if light_color == "KIRMIZI":
            time_factor = (remaining_time / total_time)
        
            current_risk_threshold = base_risk * time_factor
            
            roll = random.uniform(0, 100)
            
            if roll <= current_risk_threshold:
                self.speed = random.randint(80, 120)
                return "VIOLATION"
            else:
                self.speed = 0
                return "STOP"

        elif light_color == "YEŞİL":
            if remaining_time == total_time:
                if random.randint(1, 100) <= 5: 
                    self.speed = 0
                    return "STALL"
            
            if self.speed == 0:
                self.speed = random.randint(30, 60)
            return "MOVE"
            
        return "WAIT"


    def increment_violation(self):
        self.violation_count += 1
        
    @staticmethod
    def is_speed_valid(speed):
        return isinstance(speed, (int, float)) and 0 <= speed <= 400

    @classmethod
    def default_speed_limit(cls):
        return 120
    
    
    @abstractmethod
    def random_behavior(self):
        pass
    
    @abstractmethod
    def vehicle_info(self):
        location_text = self.location.location_info() if self.location else "Bilinmiyor"
        return (
            "--------------------------------\n"
            "ARAÇ BİLGİ KARTI\n"
            f"Plaka  : {self.license_plate}\n"
            f"Konum  : {location_text}\n"
            f"Hız    : {self.speed} km/s\n"
            "--------------------------------"
        )
    
