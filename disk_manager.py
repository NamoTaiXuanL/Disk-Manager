#!/usr/bin/env python
# -*- coding: utf-8 -*-
# 磁盘管理器 - 识别功能
# lilith项目组Seraphiel

import psutil
import platform
import wmi
from typing import List, Dict, Any


def get_detailed_disk_info() -> List[Dict[str, Any]]:
    """获取详细的磁盘分区信息，包括特殊分区和盘符信息"""
    disks = []
    
    # 使用WMI获取详细的磁盘信息
    try:
        c = wmi.WMI()
        
        # 获取物理磁盘信息
        physical_disks = {}
        for disk in c.Win32_DiskDrive():
            physical_disks[disk.Index] = {
                'model': disk.Model or '未知磁盘',
                'size': int(disk.Size) if disk.Size else 0,
                'interface_type': disk.InterfaceType or '未知接口'
            }
        
        # 获取所有逻辑磁盘信息（包含盘符）
        logical_disks = {}
        for logical_disk in c.Win32_LogicalDisk():
            if logical_disk.DeviceID:
                logical_disks[logical_disk.DeviceID] = {
                    'volume_name': logical_disk.VolumeName or '',
                    'drive_type': logical_disk.DriveType
                }
        
        # 获取所有磁盘分区
        for partition in c.Win32_DiskPartition():
            # 获取关联的逻辑磁盘信息
            drive_letter = ''
            volume_name = ''
            
            # 尝试通过关联获取盘符信息
            for assoc in partition.associators("Win32_LogicalDiskToPartition"):
                if hasattr(assoc, 'DeviceID'):
                    drive_letter = assoc.DeviceID
                    if drive_letter in logical_disks:
                        volume_name = logical_disks[drive_letter]['volume_name']
                    break
            
            # 获取物理磁盘信息
            disk_model = '未知磁盘'
            disk_interface = '未知接口'
            if partition.DiskIndex in physical_disks:
                disk_info = physical_disks[partition.DiskIndex]
                disk_model = disk_info['model']
                disk_interface = disk_info['interface_type']
            
            partition_info = {
                'device_id': partition.DeviceID,
                'drive_letter': drive_letter,
                'volume_name': volume_name,
                'type': partition.Type,
                'size': int(partition.Size) if partition.Size else 0,
                'bootable': partition.Bootable,
                'boot_partition': partition.BootPartition,
                'primary_partition': partition.PrimaryPartition,
                'disk_index': partition.DiskIndex,
                'index': partition.Index,
                'starting_offset': int(partition.StartingOffset) if partition.StartingOffset else 0,
                'block_size': int(partition.BlockSize) if partition.BlockSize else 0,
                'number_of_blocks': int(partition.NumberOfBlocks) if partition.NumberOfBlocks else 0,
                'disk_model': disk_model,
                'disk_interface': disk_interface
            }
            disks.append(partition_info)
            
    except Exception as e:
        print(f"WMI获取分区信息失败: {e}")
    
    return disks


def get_disk_groups(partitions: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    """按硬盘型号分组分区信息"""
    disk_groups = {}
    
    for partition in partitions:
        disk_key = f"{partition['disk_model']} (接口: {partition['disk_interface']})"
        if disk_key not in disk_groups:
            disk_groups[disk_key] = []
        disk_groups[disk_key].append(partition)
    
    return disk_groups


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
    """获取分区类型描述，包括系统数据分区别名"""
    type_map = {
        "GPT: System": "EFI系统分区 (ESP) - 系统引导",
        "GPT: Microsoft reserved": "Microsoft保留分区 (MSR) - 系统保留",
        "GPT: Basic data": "基本数据分区",
        "GPT: Recovery": "恢复分区 - 系统恢复",
        "GPT: OEM": "OEM分区 - 厂商预装",
        "GPT: LDM metadata": "LDM元数据分区 - 动态磁盘",
        "GPT: LDM data": "LDM数据分区 - 动态磁盘",
        "GPT: Microsoft recovery": "Microsoft恢复分区 - 系统恢复",
        "MBR: Primary": "主分区",
        "MBR: Extended": "扩展分区",
        "MBR: Logical": "逻辑分区",
        # Windows系统分区别名识别
        "System": "系统分区",
        "Boot": "启动分区", 
        "Recovery": "恢复分区",
        "Reserved": "保留分区",
        # 常见文件系统类型
        "NTFS": "NTFS文件系统",
        "FAT32": "FAT32文件系统",
        "exFAT": "exFAT文件系统",
        "FAT": "FAT文件系统"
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
        print(f"  盘符: {partition['drive_letter'] or '无'}")
        print(f"  卷标: {partition['volume_name'] or '无'}")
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