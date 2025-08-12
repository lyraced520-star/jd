import logging
import os
from datetime import datetime


def init_logger(config):
    log_level = config.get("logging", {}).get("level", "INFO")
    log_format = config.get("logging", {}).get("format", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    log_filedir = config.get("logging", {}).get("filedir", "data/logs")

    logs_dir = str(config['root_path'] / log_filedir)
    if not os.path.exists(logs_dir):
        os.makedirs(logs_dir)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file_name = f"chat_{timestamp}.log"
    log_file_path = os.path.join(logs_dir, log_file_name)

    # 配置处理器
    handlers = []

    # 文件输出handler
    file_handler = logging.FileHandler(log_file_path, encoding="utf-8")
    file_handler.setFormatter(logging.Formatter(log_format))
    handlers.append(file_handler)

    # 同时在控制台输出日志
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter(log_format))
    handlers.append(console_handler)

    logging.basicConfig(
        level=log_level.upper(),
        handlers=handlers
    )

    logger = logging.getLogger(__name__)
    logger.info("################### Chat Service Started ####################")
    return logger

