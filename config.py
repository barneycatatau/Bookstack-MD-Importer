
from configparser import ConfigParser

def load_config(path="config.cfg"):
    p = ConfigParser()
    with open(path, encoding="utf-8") as f:
        content="[main]\n"+f.read()
    p.read_string(content)
    return dict(p["main"])
