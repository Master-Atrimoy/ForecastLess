from __future__ import annotations
from pathlib import Path
from hydra import compose, initialize_config_dir
from omegaconf import OmegaConf
from weather_decision_assistant.schemas.config import RootConfig


def load_config() -> RootConfig:
    config_dir = str((Path(__file__).resolve().parents[3] / "configs"))
    with initialize_config_dir(config_dir=config_dir, version_base=None):
        cfg = compose(config_name="config")
        cfg_dict = OmegaConf.to_container(cfg, resolve=True)
    return RootConfig.model_validate(cfg_dict)
