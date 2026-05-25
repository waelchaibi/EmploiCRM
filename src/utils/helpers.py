"""Utilities - Config, paths, logging"""
import yaml
from pathlib import Path
from typing import Dict, Any
import logging

PROJECT_ROOT = Path(__file__).parent.parent.parent

def load_config() -> Dict[str, Any]:
    """Load configuration from YAML"""
    cfg_path = PROJECT_ROOT / "config" / "config.yml"
    with open(cfg_path) as f:
        return yaml.safe_load(f)

def get_data_path(filename: str, is_raw: bool = True) -> Path:
    """Get path to data file"""
    folder = "raw" if is_raw else "processed"
    return PROJECT_ROOT / "data" / folder / filename


def get_processed_dir() -> Path:
    return PROJECT_ROOT / "data" / "processed"

def get_model_path(filename: str) -> Path:
    """Get path to model file"""
    return PROJECT_ROOT / "models" / filename

def get_output_path(filename: str) -> Path:
    """Get path to output file"""
    return PROJECT_ROOT / "outputs" / filename

def ensure_project_dirs() -> None:
    """Create necessary directories"""
    for d in [
        PROJECT_ROOT / "data" / "raw",
        PROJECT_ROOT / "data" / "processed",
        PROJECT_ROOT / "models",
        PROJECT_ROOT / "outputs",
    ]:
        d.mkdir(parents=True, exist_ok=True)
    try:
        from src.db.database import init_db

        init_db()
    except Exception:
        pass

# Alias for backward compatibility
ensure_dirs = ensure_project_dirs

def setup_logging(name: str) -> logging.Logger:
    """Setup logging"""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger
