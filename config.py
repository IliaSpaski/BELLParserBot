import json
import os


class Config:
    def __init__(self, config_path="./config.json", env: str | None = None) -> None:
        self.config_path = config_path
        if isinstance(env, str):
            self.env = env.lower()
        elif (os_env := os.environ.get("ENV", None)):
            self.env = os_env.lower()
        else:
            self.env = "dev"
    
    def get(self, name):
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                config_data = json.load(f)
                env_config = config_data.get(self.env, None)
                if not env_config:
                    raise EnvironmentError("Specified environment is not declared in the config")
                return env_config.get(name, None)
        except (FileNotFoundError, IOError) as e:
            raise EnvironmentError("Failed to read config file") from e
