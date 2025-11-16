#!/usr/bin/env python
# -*- coding: utf-8 -*-
# 磁盘管理器 - 识别功能
# lilith项目组Seraphiel

import psutil
import platform
import wmi
from typing import List, Dict, Any


def get_detailed_disk_info() -> List[Dict[str, Any]]:
    """获取详细的磁盘分区信息，包括特殊分区"""
    disks = []
    
    # 使用WMI获取详细的磁盘信息
    try:
        c = wmi.WMI()
        
        # 获取所有磁盘分区
        for partition in c.Win32_DiskPartition():
            partition_info = {
                'device_id': partition.DeviceID,
                'type': partition.Type,
                'size': int(partition.Size) if partition.Size else 0,
                'bootable': partition.Bootable,
                'boot_partition': partition.BootPartition,
                'primary_partition': partition.PrimaryPartition,
                'disk_index': partition.DiskIndex,
                'index': partition.Index,
                'starting_offset': int(partition.StartingOffset) if partition.StartingOffset else 0,
                'block_size': int(partition.BlockSize) if partition.BlockSize else 0,
                'number_of_blocks': int(partition.NumberOfBlocks) if partition.NumberOfBlocks else 0
            }
            disks.append(partition_info)
            
    except Exception as e:
        print(f"WMI获取分区信息失败: {e}")
    
    return disks


def get_mounted_partitions() -> List[Dict[str, Any]]:
    """获取已挂载的分区信息"""
    mounted_disks = []
    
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
            mounted_disks.append(disk_info)
        except PermissionError:
            # 跳过无权限访问的分区
            continue
    
    return mounted_disks


def format_size(size_bytes: int) -> str:
    """格式化字节大小为易读格式"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} PB"


def get_partition_type_description(partition_type: str) -> str:
    """获取分区类型描述"""
    type_map = {
        "GPT: System": "EFI系统分区 (ESP)",
        "GPT: Microsoft reserved": "Microsoft保留分区 (MSR)",
        "GPT: Basic data": "基本数据分区",
        "GPT: Recovery": "恢复分区",
        "GPT: OEM": "OEM分区",
        "GPT: LDM metadata": "LDM元数据分区",
        "GPT: LDM data": "LDM数据分区",
        "GPT: Microsoft recovery": "Microsoft恢复分区",
        "MBR: Primary": "主分区",
        "MBR: Extended": "扩展分区",
        "MBR: Logical": "逻辑分区"
    }
    return type_map.get(partition_type, partition_type)


def display_detailed_disk_info():
    """显示详细的磁盘信息"""
    print("=" * 80)
    print("磁盘管理器 - 详细分区识别功能")
    print("=" * 80)
    
    # 获取所有分区信息
    all_partitions = get_detailed_disk_info()
    mounted_partitions = get_mounted_partitions()
    
    print(f"\n发现 {len(all_partitions)} 个分区 (包括特殊分区)")
    print(f"其中 {len(mounted_partitions)} 个分区已挂载")
    
    # 显示所有分区
    print("\n" + "=" * 80)
    print("所有分区列表:")
    print("=" * 80)
    
    for i, partition in enumerate(all_partitions, 1):
        print(f"\n分区 {i}:")
        print(f"  设备ID: {partition['device_id']}")
        print(f"  分区类型: {get_partition_type_description(partition['type'])}")
        print(f"  大小: {format_size(partition['size'])}")
        print(f"  可启动: {'是' if partition['bootable'] else '否'}")
        print(f"  启动分区: {'是' if partition['boot_partition'] else '否'}")
        print(f"  主分区: {'是' if partition['primary_partition'] else '否'}")
        print(f"  磁盘索引: {partition['disk_index']}")
        print(f"  分区索引: {partition['index']}")
    
    # 显示已挂载分区
    print("\n" + "=" * 80)
    print("已挂载分区:")
    print("=" * 80)
    
    for i, disk in enumerate(mounted_partitions, 1):
        print(f"\n分区 {i}:")
        print(f"  设备: {disk['device']}")
        print(f"  挂载点: {disk['mountpoint']}")
        print(f"  文件系统: {disk['fstype']}")
        print(f"  总容量: {format_size(disk['total_size'])}")
        print(f"  已使用: {format_size(disk['used_size'])} ({disk['percent_used']:.1f}%)")
        print(f"  可用空间: {format_size(disk['free_size'])}")
        print(f"  选项: {disk['opts']}")


if __name__ == "__main__":
    display_detailed_disk_info()