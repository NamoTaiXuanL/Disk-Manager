#!/usr/bin/env python
# -*- coding: utf-8 -*-
# 磁盘管理器 - 图形界面
# lilith项目组Seraphiel

import tkinter as tk
from tkinter import ttk, messagebox
import psutil
import wmi
from typing import List, Dict, Any


class DiskManagerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("磁盘管理器")
        self.root.geometry("800x500")
        
        self.setup_ui()
        self.refresh_disks()
    
    def setup_ui(self):
        """设置用户界面"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 标题
        title_label = ttk.Label(main_frame, text="磁盘管理器", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 10))
        
        # 刷新按钮
        refresh_btn = ttk.Button(main_frame, text="刷新", command=self.refresh_disks)
        refresh_btn.grid(row=0, column=2, sticky=tk.E, pady=(0, 10))
        
        # 创建树状视图
        columns = ("device", "mountpoint", "fstype", "total_size", "used", "free", "percent")
        self.tree = ttk.Treeview(main_frame, columns=columns, show="headings", height=15)
        
        # 设置列标题
        self.tree.heading("device", text="设备")
        self.tree.heading("mountpoint", text="挂载点")
        self.tree.heading("fstype", text="文件系统")
        self.tree.heading("total_size", text="总容量")
        self.tree.heading("used", text="已使用")
        self.tree.heading("free", text="可用空间")
        self.tree.heading("percent", text="使用率")
        
        # 设置列宽度
        self.tree.column("device", width=100)
        self.tree.column("mountpoint", width=150)
        self.tree.column("fstype", width=80)
        self.tree.column("total_size", width=100)
        self.tree.column("used", width=100)
        self.tree.column("free", width=100)
        self.tree.column("percent", width=80)
        
        self.tree.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # 状态栏
        self.status_var = tk.StringVar()
        self.status_var.set("就绪")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
    
    def format_size(self, size_bytes: int) -> str:
        """格式化字节大小为易读格式"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} PB"
    
    def get_detailed_partition_info(self) -> List[Dict[str, Any]]:
        """获取详细的磁盘分区信息，包括特殊分区"""
        partitions = []
        
        try:
            # 使用WMI获取所有分区信息
            c = wmi.WMI()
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
                    'mounted': False,
                    'mountpoint': '',
                    'fstype': '',
                    'used': '0 B',
                    'free': self.format_size(int(partition.Size)) if partition.Size else '0 B',
                    'percent': '0.0%'
                }
                partitions.append(partition_info)
                
        except Exception as e:
            print(f"WMI获取分区信息失败: {e}")
        
        # 获取已挂载分区的使用信息
        mounted_partitions = []
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                mounted_info = {
                    'device_id': partition.device,
                    'mounted': True,
                    'mountpoint': partition.mountpoint,
                    'fstype': partition.fstype,
                    'size': usage.total,
                    'used': self.format_size(usage.used),
                    'free': self.format_size(usage.free),
                    'percent': f"{usage.percent:.1f}%"
                }
                mounted_partitions.append(mounted_info)
            except (PermissionError, OSError):
                continue
        
        # 合并信息
        for part in partitions:
            for mounted in mounted_partitions:
                if part['device_id'] == mounted['device_id']:
                    part.update(mounted)
                    break
        
        return partitions
    
    def get_partition_type_description(self, partition_type: str) -> str:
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
    
    def refresh_disks(self):
        """刷新磁盘信息"""
        try:
            # 清空现有数据
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # 获取新数据
            partitions = self.get_detailed_partition_info()
            
            # 插入数据
            for part in partitions:
                mount_status = "已挂载" if part['mounted'] else "未挂载"
                self.tree.insert("", "end", values=(
                    part['device_id'],
                    part['mountpoint'] if part['mounted'] else f"({mount_status})",
                    self.get_partition_type_description(part['type']),
                    self.format_size(part['size']),
                    part['used'],
                    part['free'],
                    part['percent']
                ))
            
            mounted_count = sum(1 for part in partitions if part['mounted'])
            self.status_var.set(f"找到 {len(partitions)} 个分区 ({mounted_count} 个已挂载)")
            
        except Exception as e:
            messagebox.showerror("错误", f"获取磁盘信息时出错: {str(e)}")
            self.status_var.set("错误: 获取磁盘信息失败")


def main():
    """主函数"""
    root = tk.Tk()
    app = DiskManagerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()