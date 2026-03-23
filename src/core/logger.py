"""
日志系统配置模块

使用 loguru 库提供结构化日志功能,特点:
1. 自动日志轮转(按大小或时间)
2. 彩色终端输出
3. 异常堆栈自动记录
4. 多级别日志(DEBUG, INFO, WARNING, ERROR, CRITICAL)

作者: AI Agent Learning Project
日期: 2026-03-23
"""

import sys
from pathlib import Path
from typing import Optional
from loguru import logger


def setup_logger(
    log_level: str = "INFO",
    log_dir: str = "logs",
    retention: str = "7 days",
    rotation: str = "10 MB"
) -> logger:
    """
    配置并初始化日志系统
    
    参数:
        log_level: 日志级别,可选 DEBUG, INFO, WARNING, ERROR, CRITICAL
        log_dir: 日志文件保存目录
        retention: 日志保留时间,例如 "7 days", "1 week"
        rotation: 日志轮转大小,例如 "10 MB", "100 KB"
    
    返回:
        logger: 配置好的 logger 实例
    
    工作原理:
        1. 移除 loguru 默认的 handler(避免重复输出)
        2. 添加终端输出 handler(彩色格式)
        3. 添加文件输出 handler(完整日志)
        4. 添加错误日志 handler(只记录 ERROR 及以上)
    """
    # 创建日志目录(如果不存在)
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)
    
    # 移除默认 handler,避免重复输出
    logger.remove()
    
    # ============================================
    # Handler 1: 终端输出(彩色,简洁格式)
    # ============================================
    logger.add(
        sys.stderr,  # 输出到标准错误流
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
            "<level>{message}</level>"
        ),
        level=log_level,  # 日志级别
        colorize=True,    # 启用彩色输出
        backtrace=True,   # 显示完整异常堆栈
        diagnose=True     # 显示变量值(调试用)
    )
    
    # ============================================
    # Handler 2: 完整日志文件(所有级别)
    # ============================================
    logger.add(
        log_path / "agent_{time:YYYY-MM-DD}.log",  # 按日期命名
        format=(
            "{time:YYYY-MM-DD HH:mm:ss.SSS} | "
            "{level: <8} | "
            "{name}:{function}:{line} | "
            "{message}"
        ),
        level="DEBUG",      # 记录所有级别的日志
        rotation=rotation,  # 文件大小超过此值时轮转
        retention=retention,  # 保留最近 N 天的日志
        compression="zip",  # 旧日志压缩为 zip
        encoding="utf-8",   # 支持中文
        backtrace=True,
        diagnose=True
    )
    
    # ============================================
    # Handler 3: 错误日志文件(仅 ERROR 及以上)
    # ============================================
    logger.add(
        log_path / "agent_error_{time:YYYY-MM-DD}.log",
        format=(
            "{time:YYYY-MM-DD HH:mm:ss.SSS} | "
            "{level: <8} | "
            "{name}:{function}:{line} | "
            "{message}\n"
            "{exception}"  # 完整异常信息
        ),
        level="ERROR",      # 只记录错误
        rotation=rotation,
        retention="30 days",  # 错误日志保留 30 天
        compression="zip",
        encoding="utf-8",
        backtrace=True,
        diagnose=True
    )
    
    # 记录日志系统初始化成功
    logger.info(f"日志系统初始化成功: level={log_level}, dir={log_dir}")
    
    return logger


def get_logger():
    """
    获取全局 logger 实例
    
    返回:
        logger: 全局单例 logger
    
    使用示例:
        from src.core.logger import get_logger
        logger = get_logger()
        logger.info("这是一条日志")
    """
    return logger


# 模块级别的便捷函数
def debug(message: str, **kwargs):
    """记录 DEBUG 级别日志"""
    logger.debug(message, **kwargs)


def info(message: str, **kwargs):
    """记录 INFO 级别日志"""
    logger.info(message, **kwargs)


def warning(message: str, **kwargs):
    """记录 WARNING 级别日志"""
    logger.warning(message, **kwargs)


def error(message: str, **kwargs):
    """记录 ERROR 级别日志"""
    logger.error(message, **kwargs)


def critical(message: str, **kwargs):
    """记录 CRITICAL 级别日志"""
    logger.critical(message, **kwargs)


# 使用示例(仅用于演示,不会执行)
if __name__ == "__main__":
    """
    日志系统测试
    
    运行方式: python src/core/logger.py
    """
    # 初始化日志系统
    setup_logger(log_level="DEBUG", log_dir="logs")
    
    # 测试各级别日志
    logger.debug("这是 DEBUG 日志 - 用于调试信息")
    logger.info("这是 INFO 日志 - 用于一般信息")
    logger.warning("这是 WARNING 日志 - 用于警告信息")
    logger.error("这是 ERROR 日志 - 用于错误信息")
    logger.critical("这是 CRITICAL 日志 - 用于严重错误")
    
    # 测试异常记录
    try:
        result = 1 / 0  # 故意触发异常
    except Exception as e:
        logger.exception("捕获到异常")  # 自动记录完整堆栈
    
    logger.success("日志系统测试完成 ✓")
