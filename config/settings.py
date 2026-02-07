"""
配置加载模块
"""

import yaml
import os
from typing import Dict, Any

def load_config(config_path: str = 'config/config.yaml') -> Dict[str, Any]:
    """
    加载配置文件
    
    Args:
        config_path: 配置文件路径
    
    Returns:
        配置字典
    """
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"配置文件不存在: {config_path}")
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    return config

def get_config_value(config: Dict, key_path: str, default: Any = None) -> Any:
    """
    获取配置值 (支持点号路径)
    
    Args:
        config: 配置字典
        key_path: 点号分隔的路径 (如 "notifications.telegram.enabled")
        default: 默认值
    
    Returns:
        配置值
    """
    keys = key_path.split('.')
    value = config
    
    for key in keys:
        if isinstance(value, dict):
            value = value.get(key)
        else:
            return default
    
    return value if value is not None else default