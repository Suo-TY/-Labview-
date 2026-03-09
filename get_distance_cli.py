#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
命令行接口版本 - 供LabVIEW System Exec调用
运行一次，输出一个距离值后退出
"""

import sys
import os
import time
import atexit
import signal

sys.path.append('E:\\Trae\\Trae_CN\\Profiles\\SDM_18')

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from laser_sensor import LaserSensor

# 全局变量，用于清理
_sensor_instance = None

def cleanup_resources():
    """清理资源函数"""
    global _sensor_instance
    if _sensor_instance:
        try:
            _sensor_instance.close()
        except:
            pass
        _sensor_instance = None

def signal_handler(signum, frame):
    """信号处理函数"""
    cleanup_resources()
    sys.exit(0)

# 注册清理函数
atexit.register(cleanup_resources)
signal.signal(signal.SIGTERM, signal_handler)
signal.signal(signal.SIGINT, signal_handler)

if __name__ == "__main__":
    _sensor_instance = LaserSensor(port='COM8')
    
    try:
        # 初始化传感器（只做一次）
        if not _sensor_instance.initialize():
            print(-1, flush=True)
            sys.stdout.flush()  # 确保输出立即发送
            sys.exit(1)
        
        # 读取一次距离值
        try:
            distance = _sensor_instance.read_distance()
            if distance is not None:
                print(distance, flush=True)
                sys.stdout.flush()  # 确保输出立即发送
            else:
                print(-1, flush=True)
                sys.stdout.flush()  # 确保输出立即发送
        except Exception as e:
            print(-1, flush=True)
            sys.stdout.flush()  # 确保输出立即发送
                
    except KeyboardInterrupt:
        # 捕获Ctrl+C，优雅退出
        print(-1, flush=True)
        sys.stdout.flush()  # 确保输出立即发送
    finally:
        # 清理资源
        cleanup_resources()
