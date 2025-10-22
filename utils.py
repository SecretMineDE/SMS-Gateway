import logging
import yaml
import json
import os


def get_logger(name):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    formatter = logging.Formatter(
       "{asctime} - {levelname} - {message}",
        style="{",
        datefmt="%Y-%m-%d %H:%M",
    )
    console = logging.StreamHandler()
    console.setLevel(logging.DEBUG)
    logger.addHandler(console)
    return logger

log = get_logger("utils")

# crude caching
config = None
config_filename = None


def get_config_filename():
    global config_filename

    if config_filename is not None:
        return config_filename

    filenames = [
        "/config/config.yml",
        "/config/config.yaml",
        "config.yml",
        "config.yaml"
    ]

    for f in filenames:
        if os.path.exists(f):
            config_filename = f
            return f
    
    return None


def get_config():
    global config
    if config is not None:
        return config
    
    filename = get_config_filename()
    if filename is None:
        log.critical("Could not find config file. Exiting")
        exit(1)

    with open(filename, 'r') as f:
        config = yaml.load(f, Loader=yaml.SafeLoader)

    return config


def is_json(myjson):
    try:
        json.loads(myjson)
    except ValueError as e:
        return False
    return True

