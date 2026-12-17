import json

SETTINGS = "json/config.json"
DEFAULTS = "json/defaults.json"

def update_setting(key,value):
    with open(SETTINGS, "r") as f:
        settings = json.load(f)
        settings[key] = value
    with open(SETTINGS, "w") as f:
        json.dump(settings, f, indent=4)

def dump_settings(settings: dict):
    with open(SETTINGS, "w") as f:
        json.dump(settings, f, indent=4)

def get_setting(key: str,default = None):
    with open(SETTINGS, "r") as f:
        return json.load(f).get(key,default)
    
def get_settings() -> dict:
    with open(SETTINGS, "r") as f:
        return json.load(f)

def get_defaults() -> dict:
    with open(DEFAULTS, "r") as f:
        return json.load(f)
    
def restore_default():
    with open(DEFAULTS, "r") as f:
        settings = json.load(f)
    with open(SETTINGS, "w") as f:
        json.dump(settings, f, indent=4)