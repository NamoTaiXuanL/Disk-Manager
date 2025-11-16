#!/usr/bin/env python
# -*- coding: utf-8 -*-
# 磁盘管理器 - 识别功能
# lilith项目组Seraphiel

import psutil
import platform
import wmi
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext
from typing import List, Dict, Any


def get_detailed_disk_info() -> List[Dict[str, Any]]:
    """获取详细的磁盘分区信息，包括特殊分区和盘符信息"""
    disks = []
    
    # 使用WMI获取详细的磁盘信息
    try:
        c = wmi.WMI()
        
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


class DiskManagerGUI:
    """磁盘管理器图形界面"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("磁盘管理器 - lilith项目组Seraphiel")
        self.root.geometry("1000x700")
        
        self.setup_ui()
        self.refresh_data()
    
    def setup_ui(self):
        """设置用户界面"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 标题
        title_label = ttk.Label(main_frame, text="磁盘管理器 - 详细分区识别", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # 刷新按钮
        refresh_btn = ttk.Button(main_frame, text="刷新数据", command=self.refresh_data)
        refresh_btn.grid(row=1, column=0, pady=(0, 10))
        
        # 统计信息
        self.stats_label = ttk.Label(main_frame, text="")
        self.stats_label.grid(row=1, column=1, pady=(0, 10))
        
        # 笔记本控件（标签页）
        notebook = ttk.Notebook(main_frame)
        notebook.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # 所有分区标签页
        all_partitions_frame = ttk.Frame(notebook, padding="5")
        notebook.add(all_partitions_frame, text="所有分区")
        
        # 已挂载分区标签页
        mounted_partitions_frame = ttk.Frame(notebook, padding="5")
        notebook.add(mounted_partitions_frame, text="已挂载分区")
        
        # 创建表格
        self.setup_all_partitions_table(all_partitions_frame)
        self.setup_mounted_partitions_table(mounted_partitions_frame)
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
    
    def setup_all_partitions_table(self, parent):
        """设置所有分区表格"""
        columns = ("device_id", "drive_letter", "volume_name", "type", "size", 
                  "bootable", "boot_partition", "primary_partition")
        
        tree = ttk.Treeview(parent, columns=columns, show="headings", height=15)
        
        # 设置列标题
        tree.heading("device_id", text="设备ID")
        tree.heading("drive_letter", text="盘符")
        tree.heading("volume_name", text="卷标")
        tree.heading("type", text="分区类型")
        tree.heading("size", text="大小")
        tree.heading("bootable", text="可启动")
        tree.heading("boot_partition", text="启动分区")
        tree.heading("primary_partition", text="主分区")
        
        # 设置列宽度
        tree.column("device_id", width=120)
        tree.column("drive_letter", width=60)
        tree.column("volume_name", width=100)
        tree.column("type", width=150)
        tree.column("size", width=100)
        tree.column("bootable", width=60)
        tree.column("boot_partition", width=80)
        tree.column("primary_partition", width=80)
        
        # 滚动条
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(0, weight=1)
        
        self.all_partitions_tree = tree
    
    def setup_mounted_partitions_table(self, parent):
        """设置已挂载分区表格"""
        columns = ("device", "mountpoint", "fstype", "total_size", "used_size", 
                  "free_size", "percent_used", "opts")
        
        tree = ttk.Treeview(parent, columns=columns, show="headings", height=15)
        
        # 设置列标题
        tree.heading("device", text="设备")
        tree.heading("mountpoint", text="挂载点")
        tree.heading("fstype", text="文件系统")
        tree.heading("total_size", text="总容量")
        tree.heading("used_size", text="已使用")
        tree.heading("free_size", text="可用空间")
        tree.heading("percent_used", text="使用率")
        tree.heading("opts", text="选项")
        
        # 设置列宽度
        tree.column("device", width=100)
        tree.column("mountpoint", width=100)
        tree.column("fstype", width=80)
        tree.column("total_size", width=100)
        tree.column("used_size", width=100)
        tree.column("free_size", width=100)
        tree.column("percent_used", width=80)
        tree.column("opts", width=150)
        
        # 滚动条
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(0, weight=1)
        
        self.mounted_partitions_tree = tree
    
    def refresh_data(self):
        """刷新磁盘数据"""
        # 在后台线程中获取数据，避免界面卡顿
        def get_data():
            all_partitions = get_detailed_disk_info()
            mounted_partitions = get_mounted_partitions()
            
            # 在主线程中更新UI
            self.root.after(0, lambda: self.update_ui(all_partitions, mounted_partitions))
        
        threading.Thread(target=get_data, daemon=True).start()
    
    def update_ui(self, all_partitions, mounted_partitions):
        """更新用户界面"""
        # 更新统计信息
        stats_text = f"发现 {len(all_partitions)} 个分区 (包括特殊分区), 其中 {len(mounted_partitions)} 个已挂载"
        self.stats_label.config(text=stats_text)
        
        # 清空表格
        for item in self.all_partitions_tree.get_children():
            self.all_partitions_tree.delete(item)
        for item in self.mounted_partitions_tree.get_children():
            self.mounted_partitions_tree.delete(item)
        
        # 更新所有分区表格
        for partition in all_partitions:
            self.all_partitions_tree.insert("", "end", values=(
                partition['device_id'],
                partition['drive_letter'] or '无',
                partition['volume_name'] or '无',
                get_partition_type_description(partition['type']),
                format_size(partition['size']),
                '是' if partition['bootable'] else '否',
                '是' if partition['boot_partition'] else '否',
                '是' if partition['primary_partition'] else '否'
            ))
        
        # 更新已挂载分区表格
        for disk in mounted_partitions:
            self.mounted_partitions_tree.insert("", "end", values=(
                disk['device'],
                disk['mountpoint'],
                disk['fstype'],
                format_size(disk['total_size']),
                format_size(disk['used_size']),
                format_size(disk['free_size']),
                f"{disk['percent_used']:.1f}%",
                disk['opts']
            ))


def run_gui():
    """运行图形界面"""
    root = tk.Tk()
    app = DiskManagerGUI(root)
    root.mainloop()


def main():
    """主函数 - 同时运行命令行和图形界面"""
    print("=" * 80)
    print("磁盘管理器启动中...")
    print("=" * 80)
    
    # 在后台线程中启动GUI
    gui_thread = threading.Thread(target=run_gui, daemon=True)
    gui_thread.start()
    
    # 在主线程中运行命令行界面
    display_detailed_disk_info()
    
    print("\n图形界面已启动，命令行界面显示完成。")
    print("GUI窗口保持打开状态，可以继续使用...")


if __name__ == "__main__":
    main()