#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 磁盘管理器 - 识别功能
# lilith项目组Seraphiel

import psutil
import platform
from typing import List, Dict, Any


def get_disk_info() -> List[Dict[str, Any]]:
    """获取所有磁盘分区信息"""
    disks = []
    
    # 获取磁盘分区信息
    for partition in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            disk_info = {
                'device': partition.device,
                'mountpoint': partition.mountpoint,
                'fstype': partition.fstype,
                'opts': partition.opts,
                'total_size': usage.total,
                'used_size': usage.used,
                'free_size': usage.free,
                'percent_used': usage.percent
            }
            disks.append(disk_info)
        except PermissionError:
            # 跳过无权限访问的分区
            continue
    
    return disks


def format_size(size_bytes: int) -> str:
    """格式化字节大小为易读格式"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} PB"


def display_disk_info():
    """显示磁盘信息"""
    print("=" * 60)
    print("磁盘管理器 - 识别功能")
    print("=" * 60)
    
    disks = get_disk_info()
    
    if not disks:
        print("未找到任何磁盘分区")
        return
    
    for i, disk in enumerate(disks, 1):
        print(f"\n分区 {i}:")
        print(f"  设备: {disk['device']}")
        print(f"  挂载点: {disk['mountpoint']}")
        print(f"  文件系统: {disk['fstype']}")
        print(f"  总容量: {format_size(disk['total_size'])}")
        print(f"  已使用: {format_size(disk['used_size'])} ({disk['percent_used']:.1f}%)")
        print(f"  可用空间: {format_size(disk['free_size'])}")
        print(f"  选项: {disk['opts']}")
    
    print(f"\n总共发现 {len(disks)} 个分区")


if __name__ == "__main__":
    display_disk_info()