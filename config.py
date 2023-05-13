import json
import os


class Config:
    def __init__(self, config_path="./config.json", env: str | None = None) -> None:
        self.config_path = config_path
        if isinstance(env, str):
            self.env = env.lower()
        elif _os_env := os.environ.get("ENV", None):
            self.env = _os_env
        else:
            self.env = "dev"
    

    def get(self, name):
        with open(self.config_path, "r", encoding="utf-8") as f:
            c = json.loads(f.read()).get(self.env, None)
            if not c:
                raise EnvironmentError("Specified environment is not declared in the config")
            return c.get(name, None)