import json


class Config:
    def __init__(self, config_path="./config.json") -> None:
        self.config_path = config_path
    

    def get(self, name):
        with open(self.config_path, "r", encoding="utf-8") as f:
            c = json.loads(f.read()).get(name, None)
        return c