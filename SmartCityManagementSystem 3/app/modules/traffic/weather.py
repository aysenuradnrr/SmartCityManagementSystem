import random

class WeatherService:
    SUNNY = "Güneşli"
    RAINY = "Yağmurlu"
    SNOWY = "Karlı"
    FOGGY = "Sisli"
    
    def __init__(self):
        self.__current_weather = self.SUNNY
        self.__road_condition = "Kuru"
        self.__visibility_percentage = 100 
        self.__accident_risk = 0 
        
    @property
    def current_weather(self):
        return self.__current_weather
    @current_weather.setter
    def current_weather(self, value):
        self.__current_weather = value
    @property
    def road_condition(self):
        return self.__road_condition
    @road_condition.setter      
    def road_condition(self, value):
        self.__road_condition = value
    @property
    def visibility_percentage(self):
        return self.__visibility_percentage
    @visibility_percentage.setter
    def visibility_percentage(self, value):
        self.__visibility_percentage = value
    @property
    def accident_risk(self):
        return self.__accident_risk
    @accident_risk.setter
    def accident_risk(self, value):
        self.__accident_risk = value    
    
    
    def generate_random_weather(self):
        options = [self.SUNNY, self.RAINY, self.SNOWY, self.FOGGY]
        possibility_weights = [50, 20, 10, 20] 
        
        self.current_weather = random.choices(options, weights= possibility_weights, k=1)[0]
        self.__update_conditions()
        
    def __update_conditions(self):
        if self.current_weather == self.SUNNY:
            self.road_condition = "Kuru ve Temiz"
            self.visibility_percentage = 100
            self.accident_risk = 1
            
        elif self.current_weather == self.RAINY:
            self.road_condition = "Islak ve Kaygan"
            self.visibility_percentage = 85
            self.accident_risk = 10
            
        elif self.current_weather == self.SNOWY:
            self.road_condition = "Buzlu ve Tehlikeli"
            self.visibility_percentage = 60
            self.accident_risk = 25
            
        elif self.current_weather == self.FOGGY:
            self.road_condition = "Nemli"
            self.visibility_percentage = 30
            self.accident_risk = 15

    def get_speed_limit_modifier(self):
        if self.current_weather == self.SUNNY: return 1.0 
        if self.current_weather == self.RAINY: return 0.8 
        if self.current_weather == self.SNOWY: return 0.5 
        if self.current_weather == self.FOGGY: return 0.6 
        return 1.0

    def check_camera_efficiency(self):
        chance = random.randint(1, 100)
        if chance > self.visibility_percentage:
            return False 
        return True

    def get_weather_report(self):
        return (
            f"---   ANLIK HAVA DURUMU RAPORU ---\n"
            f"Durum          : {self.current_weather}\n"
            f"Yol            : {self.road_condition}\n"
            f"Görüş Mesafesi : %{self.visibility_percentage}\n"
            f"Kaza Riski     : %{self.accident_risk}\n"
            f"-----------------------------------"
        )