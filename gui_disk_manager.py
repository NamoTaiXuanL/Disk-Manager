#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 磁盘管理器 - 图形界面
# lilith项目组Seraphiel

import tkinter as tk
from tkinter import ttk, messagebox
import psutil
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
    
    def get_disk_info(self) -> List[Dict[str, Any]]:
        """获取所有磁盘分区信息"""
        disks = []
        
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                disk_info = {
                    'device': partition.device,
                    'mountpoint': partition.mountpoint,
                    'fstype': partition.fstype,
                    'total_size': self.format_size(usage.total),
                    'used': self.format_size(usage.used),
                    'free': self.format_size(usage.free),
                    'percent': f"{usage.percent:.1f}%"
                }
                disks.append(disk_info)
            except (PermissionError, OSError):
                # 跳过无权限访问的分区
                continue
        
        return disks
    
    def refresh_disks(self):
        """刷新磁盘信息"""
        try:
            # 清空现有数据
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # 获取新数据
            disks = self.get_disk_info()
            
            # 插入数据
            for disk in disks:
                self.tree.insert("", "end", values=(
                    disk['device'],
                    disk['mountpoint'],
                    disk['fstype'],
                    disk['total_size'],
                    disk['used'],
                    disk['free'],
                    disk['percent']
                ))
            
            self.status_var.set(f"找到 {len(disks)} 个分区")
            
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