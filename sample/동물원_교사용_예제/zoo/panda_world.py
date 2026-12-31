class Panda:
    def __init__(self, name, height_cm=None, weight_kg=None):
        self.name = name
        self.height_cm = height_cm
        self.weight_kg = weight_kg

    def eat(self, food):
        return f"{self.name}가 {food}를 먹어요."

    def roll(self):
        return f"{self.name}가 데굴데굴 굴러요."

    def climb(self, target):
        return f"{self.name}가 {target}에 기어올라요."

    def sleep(self, place):
        return f"{self.name}가 {place}에서 자요."

fubao = Panda("푸바오")
