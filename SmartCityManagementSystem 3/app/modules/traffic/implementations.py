from base import TrafficElement
from light_states import RedLightState, GreenLightState, YellowToGreenState, YellowToRedState


class SmartCamera(TrafficElement):
    def __init__(self, id, location, status, trafic_light_status):
        super().__init__(id, location, status)
        self.__trafic_light_status = trafic_light_status
        
    @property
    def trafic_light_status(self):
        return self.__trafic_light_status
    @trafic_light_status.setter
    def trafic_light_status(self, value):
        self.__trafic_light_status = value

    
    def process(self, vehicles):
        result = []
        if self.get_status == "active":
            for vehicle in vehicles:
                if hasattr(vehicle, 'is_emergency') and vehicle.is_emergency:
                    message = f"[BİLGİ] {vehicle.license_plate} plakalı AMBULANS geçiş üstünlüğü kullandı."
                    result.append({"message": message, "vehicle": vehicle, "violation": False})
                    continue
                                             
                if SmartCamera.is_red_light_violation(self.__trafic_light_status, vehicle):
                    message = f"İhlal Tespit Edildi: {vehicle.license_plate} plakalı araç kırmızı ışıktan {vehicle.speed}km/s hızla geçti."
                    result.append({"message": message, "vehicle": vehicle, "violation": True})
                    
                else:
                    message = f"{vehicle.license_plate} plakalı {vehicle.vehicle_type} kurallara uygun hareket ediyor."
                    result.append({"message": message, "vehicle": vehicle, "violation": False})
        return result
    
    @staticmethod
    def is_red_light_violation(trafic_light_status, vehicle):
        if hasattr(vehicle, "is_emergency") and vehicle.is_emergency:
            return False
        return trafic_light_status == "red" and getattr(vehicle, "speed", 0) > 0

    @classmethod
    def create_default(cls, id, location):
        return cls(id, location, "active", "red")

# Adaptif trafik ışığı sınıfı
class AdaptiveTrafficLight(TrafficElement):
    def __init__(self, id, location, status):
        super().__init__(id, location, status)
        self.current_state = RedLightState()
        
    def swich_state(self):
        self.current_state = self.current_state.next_state()

    def get_current_color(self):
        return self.current_state.color_code
    
    def get_duration(self):
        return self.current_state.duration
    
    def process(self, vehicles):
        if IntersectionSensor.density_calculation(vehicles):
            return "Trafik ışığı süresi artırıldı. Yeni süre: 60 saniye"
        return "Trafik ışığı süresi normal. Süre: 30 saniye"
    
    @staticmethod
    def is_valid_status(status):
        return status in {"red", "yellow", "green"}

    @classmethod
    def create_default(cls, id, location):
        return cls(id, location, "green")

        
    

class IntersectionSensor(TrafficElement):
    def __init__(self, id, location, status):
        super().__init__(id, location, status)
    
    def process(self):
        pass

    @staticmethod
    def density_calculation(vehicles= None):
       if vehicles is None:
           vehicles = []
       return len(vehicles) > IntersectionSensor.threshold()
   
    @classmethod
    def threshold(cls):
        return 8
