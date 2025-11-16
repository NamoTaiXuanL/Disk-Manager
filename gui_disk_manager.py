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
    
    def get_detailed_disk_info(self) -> List[Dict[str, Any]]:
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
    
    def get_mounted_partitions(self) -> List[Dict[str, Any]]:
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
    
    def get_partition_type_description(self, partition_type: str) -> str:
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
    
    def refresh_disks(self):
        """刷新磁盘信息"""
        try:
            # 清空现有数据
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # 获取所有分区信息
            all_partitions = self.get_detailed_disk_info()
            mounted_partitions = self.get_mounted_partitions()
            
            # 合并分区信息
            partitions = []
            for part in all_partitions:
                # 查找匹配的已挂载分区
                mounted_info = None
                for mounted in mounted_partitions:
                    # WMI返回的盘符格式是 "H:"，psutil返回的是 "H:\\"，需要统一格式
                    wmi_drive = part['drive_letter']
                    psutil_drive = mounted['device'].rstrip('\\')
                    if wmi_drive == psutil_drive:
                        mounted_info = mounted
                        break
                
                if mounted_info:
                    # 已挂载分区
                    partition_data = {
                        'device_id': part['device_id'],
                        'drive_letter': part['drive_letter'],
                        'volume_name': part['volume_name'],
                        'type': part['type'],
                        'size': mounted_info['total_size'],
                        'mounted': True,
                        'mountpoint': mounted_info['mountpoint'],
                        'fstype': mounted_info['fstype'],
                        'used': self.format_size(mounted_info['used_size']),
                        'free': self.format_size(mounted_info['free_size']),
                        'percent': f"{mounted_info['percent_used']:.1f}%",
                        'disk_model': part.get('disk_model', '未知磁盘'),
                        'disk_interface': part.get('disk_interface', '未知接口')
                    }
                else:
                    # 未挂载分区
                    partition_data = {
                        'device_id': part['device_id'],
                        'drive_letter': part['drive_letter'],
                        'volume_name': part['volume_name'],
                        'type': part['type'],
                        'size': part['size'],
                        'mounted': False,
                        'mountpoint': '',
                        'fstype': '',
                        'used': '0 B',
                        'free': self.format_size(part['size']),
                        'percent': '0.0%',
                        'disk_model': part.get('disk_model', '未知磁盘'),
                        'disk_interface': part.get('disk_interface', '未知接口')
                    }
                
                partitions.append(partition_data)
            
            # 按硬盘型号分组
            disk_groups = {}
            for part in partitions:
                disk_key = f"{part['disk_model']} (接口: {part['disk_interface']})"
                if disk_key not in disk_groups:
                    disk_groups[disk_key] = []
                disk_groups[disk_key].append(part)
            
            # 插入数据到界面（按硬盘分组显示）
            mounted_count = 0
            total_count = 0
            
            for disk_name, disk_partitions in disk_groups.items():
                # 添加硬盘组标题
                group_id = self.tree.insert("", "end", text=disk_name, values=("-" * 8, "-" * 8, "-" * 8, "-" * 8, "-" * 8, "-" * 8, "-" * 8))
                
                # 添加该硬盘的所有分区
                for part in disk_partitions:
                    mount_status = "已挂载" if part['mounted'] else "未挂载"
                    display_device = part['drive_letter'] or part['device_id']
                    if part['volume_name']:
                        display_device = f"{display_device} ({part['volume_name']})"
                    
                    self.tree.insert(group_id, "end", values=(
                        display_device,
                        part['mountpoint'] if part['mounted'] else f"({mount_status})",
                        self.get_partition_type_description(part['type']),
                        self.format_size(part['size']),
                        part['used'],
                        part['free'],
                        part['percent']
                    ))
                    
                    if part['mounted']:
                        mounted_count += 1
                    total_count += 1
            
            self.status_var.set(f"找到 {total_count} 个分区 ({mounted_count} 个已挂载)，按硬盘型号分组显示")
            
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