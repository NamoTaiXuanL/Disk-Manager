#!/usr/bin/env python
# -*- coding: utf-8 -*-
# 磁盘管理器 - 识别功能
# lilith项目组Seraphiel

import psutil
import platform
import wmi
import tkinter as tk
from tkinter import ttk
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
                'model': disk.Model or f"磁盘 {disk.Index}",
                'size': int(disk.Size) if disk.Size else 0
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
            
            # 获取磁盘型号信息
            disk_model = physical_disks.get(partition.DiskIndex, {}).get('model', f"磁盘 {partition.DiskIndex}")
            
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
                'disk_model': disk_model,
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


def create_gui():
    """创建图形界面显示磁盘信息"""
    root = tk.Tk()
    root.title("磁盘管理器 - lilith项目组Seraphiel")
    
    # 设置窗口初始大小
    root.geometry("1200x800")
    
    # 创建主框架
    main_frame = ttk.Frame(root, padding="10")
    main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
    
    # 配置网格权重，使界面可扩展
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)
    main_frame.columnconfigure(0, weight=1)
    main_frame.columnconfigure(1, weight=1)
    main_frame.rowconfigure(1, weight=1)
    main_frame.rowconfigure(2, weight=1)
    
    # 获取数据
    all_partitions = get_detailed_disk_info()
    mounted_partitions = get_mounted_partitions()
    
    # 创建标签显示统计信息
    stats_label = ttk.Label(main_frame, text=f"发现 {len(all_partitions)} 个分区 (包括特殊分区), 其中 {len(mounted_partitions)} 个分区已挂载")
    stats_label.grid(row=0, column=0, columnspan=2, pady=5)
    
    # 创建所有分区表格（按硬盘型号分组）
    all_tree = create_partition_tree(main_frame, "所有分区列表（按硬盘型号分组）:", 1)
    
    # 按硬盘型号分组
    disk_groups = {}
    for partition in all_partitions:
        disk_model = partition['disk_model']
        if disk_model not in disk_groups:
            disk_groups[disk_model] = []
        disk_groups[disk_model].append(partition)
    
    # 插入分组数据
    for disk_model, partitions in disk_groups.items():
        # 插入硬盘组节点
        group_id = all_tree.insert("", "end", values=(
            f"硬盘: {disk_model}", "", "", "", "", "", ""
        ), tags=('group',))
        
        # 插入该硬盘的所有分区
        for partition in partitions:
            all_tree.insert(group_id, "end", values=(
                partition['device_id'],
                partition['drive_letter'] or '无',
                partition['volume_name'] or '无',
                get_partition_type_description(partition['type']),
                format_size(partition['size']),
                '是' if partition['bootable'] else '否',
                '是' if partition['boot_partition'] else '否'
            ), tags=('partition',))
    
    # 创建已挂载分区表格
    mounted_tree = create_partition_tree(main_frame, "已挂载分区:", 2)
    for disk in mounted_partitions:
        mounted_tree.insert("", "end", values=(
            disk['device'],
            disk['mountpoint'],
            disk['fstype'],
            format_size(disk['total_size']),
            format_size(disk['used_size']),
            f"{disk['percent_used']:.1f}%",
            format_size(disk['free_size'])
        ))
    
    root.mainloop()

def create_partition_tree(parent, title, row):
    """创建分区信息表格"""
    # 标题
    title_label = ttk.Label(parent, text=title, font=('Arial', 10, 'bold'))
    title_label.grid(row=row*2-1, column=0, columnspan=2, pady=(10, 5), sticky=tk.W)
    
    # 创建表格框架
    tree_frame = ttk.Frame(parent)
    tree_frame.grid(row=row*2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
    
    # 配置表格框架的网格权重
    tree_frame.columnconfigure(0, weight=1)
    tree_frame.rowconfigure(0, weight=1)
    
    # 创建树形表格
    if "所有分区" in title:
        columns = ("设备ID", "盘符", "卷标", "分区类型", "大小", "可启动", "启动分区")
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        # 设置列宽（使用最小宽度，允许自动扩展）
        tree.column("设备ID", width=120, minwidth=100)
        tree.column("盘符", width=60, minwidth=40)
        tree.column("卷标", width=80, minwidth=60)
        tree.column("分区类型", width=150, minwidth=100)
        tree.column("大小", width=80, minwidth=60)
        tree.column("可启动", width=60, minwidth=40)
        tree.column("启动分区", width=80, minwidth=60)
        
        # 设置列标题
        for col in columns:
            tree.heading(col, text=col)
    else:
        columns = ("设备", "挂载点", "文件系统", "总容量", "已使用", "使用率", "可用空间")
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        # 设置列宽（使用最小宽度，允许自动扩展）
        tree.column("设备", width=100, minwidth=80)
        tree.column("挂载点", width=100, minwidth=80)
        tree.column("文件系统", width=80, minwidth=60)
        tree.column("总容量", width=80, minwidth=60)
        tree.column("已使用", width=80, minwidth=60)
        tree.column("使用率", width=60, minwidth=40)
        tree.column("可用空间", width=80, minwidth=60)
        
        # 设置列标题
        for col in columns:
            tree.heading(col, text=col)
    
    # 创建滚动条
    scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    
    # 使用grid布局实现更好的自适应
    tree.grid(row=0, column=0, sticky=(tk.N, tk.S, tk.E, tk.W))
    scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
    
    # 设置分组样式
    tree.tag_configure('group', background='#f0f0f0', font=('Arial', 9, 'bold'))
    tree.tag_configure('partition', background='white')
    
    # 默认展开所有分组
    def expand_all_groups():
        for item in tree.get_children():
            tree.item(item, open=True)
    
    # 在GUI初始化完成后展开所有分组
    parent.winfo_toplevel().after(100, expand_all_groups)
    
    return tree

if __name__ == "__main__":
    # 同时显示命令行和图形界面
    display_detailed_disk_info()
    create_gui()