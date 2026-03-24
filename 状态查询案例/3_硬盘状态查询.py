# coding=utf-8

import os
import sys
import ctypes
from ctypes import *
from HCNetSDK import *

def set_sdk_init_cfg():
    strPath = os.getcwd().encode('gbk')
    sdk_ComPath = NET_DVR_LOCAL_SDK_PATH()
    sdk_ComPath.sPath = strPath
    Objdll.NET_DVR_SetSDKInitCfg(2, byref(sdk_ComPath))
    Objdll.NET_DVR_SetSDKInitCfg(3, create_string_buffer(strPath + b'\\libcrypto-1_1-x64.dll'))
    Objdll.NET_DVR_SetSDKInitCfg(4, create_string_buffer(strPath + b'\\libssl-1_1-x64.dll'))

def login_device(ip, port, username, password):
    struLoginInfo = NET_DVR_USER_LOGIN_INFO()
    struLoginInfo.sDeviceAddress = ip.encode('gbk')
    struLoginInfo.wPort = port
    struLoginInfo.sUserName = username.encode('gbk')
    struLoginInfo.sPassword = password.encode('gbk')
    struLoginInfo.bUseAsynLogin = 0
    
    struDeviceInfoV40 = NET_DVR_DEVICEINFO_V40()
    
    lUserID = Objdll.NET_DVR_Login_V40(byref(struLoginInfo), byref(struDeviceInfoV40))
    if lUserID < 0:
        print("登录失败，错误码:", Objdll.NET_DVR_GetLastError())
        return None, None
    else:
        print("登录成功，用户ID:", lUserID)
        return lUserID, struDeviceInfoV40

def get_disk_status(lUserID, disk_number):
    dwCommand = 3025
    disk_status = NET_DVR_HARDDISK_STATUS()
    disk_status.dwSize = sizeof(disk_status)
    disk_status.byVolume = disk_number
    dwReturnLen = c_uint32(0)
    
    if Objdll.NET_DVR_GetDVRConfig(lUserID, dwCommand, -1, byref(disk_status), sizeof(disk_status), byref(dwReturnLen)):
        return disk_status
    else:
        return None

def get_all_disk_status(lUserID, disk_count):
    disk_statuses = []
    for i in range(disk_count):
        disk_status = get_disk_status(lUserID, i)
        if disk_status:
            disk_statuses.append(disk_status)
    return disk_statuses

def get_device_workstate(lUserID):
    dwCommand = 3027
    workstate = NET_DVR_WORKSTATE_V30()
    dwReturnLen = c_uint32(0)
    
    if Objdll.NET_DVR_GetDVRConfig(lUserID, dwCommand, -1, byref(workstate), sizeof(workstate), byref(dwReturnLen)):
        return workstate
    else:
        return None

def format_bytes(bytes_value):
    if bytes_value >= 1024 * 1024 * 1024:
        return f"{bytes_value / (1024 * 1024 * 1024):.2f} GB"
    elif bytes_value >= 1024 * 1024:
        return f"{bytes_value / (1024 * 1024):.2f} MB"
    elif bytes_value >= 1024:
        return f"{bytes_value / 1024:.2f} KB"
    else:
        return f"{bytes_value} Bytes"

def print_disk_status(disk_status, disk_index):
    if not disk_status:
        return
    
    print(f"\n========== 硬盘 {disk_index + 1} 详细信息 ==========")
    
    status_map = {
        0: "无硬盘",
        1: "正常",
        2: "异常",
        3: "未格式化",
        4: "正在格式化",
        5: "格式化失败",
        6: "只读",
        7: "满",
        8: "错误",
        9: "未知"
    }
    
    mode_map = {
        0: "普通模式",
        1: "冗余模式",
        2: "RAID模式"
    }
    
    status_text = status_map.get(disk_status.byStatus, f"未知状态({disk_status.byStatus})")
    mode_text = mode_map.get(disk_status.byMode, f"未知模式({disk_status.byMode})")
    
    print("硬盘状态:")
    print(f"  - 硬盘编号: {disk_status.byVolume}")
    print(f"  - 状态: {status_text}")
    print(f"  - 模式: {mode_text}")
    print(f"  - 总容量: {format_bytes(disk_status.dwCapacity)}")
    print(f"  - 剩余空间: {format_bytes(disk_status.dwFreeSpace)}")
    print(f"  - 已用空间: {format_bytes(disk_status.dwCapacity - disk_status.dwFreeSpace)}")
    print(f"  - 扇区大小: {disk_status.dwSectorSize} 字节")
    
    if disk_status.dwCapacity > 0:
        used_percent = ((disk_status.dwCapacity - disk_status.dwFreeSpace) / disk_status.dwCapacity) * 100
        free_percent = (disk_status.dwFreeSpace / disk_status.dwCapacity) * 100
        print(f"  - 使用率: {used_percent:.2f}%")
        print(f"  - 剩余率: {free_percent:.2f}%")
    
    print("======================================")

def print_all_disk_status(disk_statuses):
    print("\n========== 硬盘总体状态汇总 ==========")
    
    total_capacity = 0
    total_free = 0
    normal_count = 0
    abnormal_count = 0
    no_disk_count = 0
    
    for i, disk_status in enumerate(disk_statuses):
        if disk_status.byStatus == 1:
            normal_count += 1
            total_capacity += disk_status.dwCapacity
            total_free += disk_status.dwFreeSpace
        elif disk_status.byStatus == 0:
            no_disk_count += 1
        else:
            abnormal_count += 1
    
    print(f"硬盘总数: {len(disk_statuses)}")
    print(f"正常硬盘: {normal_count}")
    print(f"异常硬盘: {abnormal_count}")
    print(f"无硬盘: {no_disk_count}")
    
    if total_capacity > 0:
        print(f"\n总容量: {format_bytes(total_capacity)}")
        print(f"总剩余空间: {format_bytes(total_free)}")
        print(f"总已用空间: {format_bytes(total_capacity - total_free)}")
        print(f"总体使用率: {((total_capacity - total_free) / total_capacity) * 100:.2f}%")
        print(f"总体剩余率: {(total_free / total_capacity) * 100:.2f}%")
    
    print("======================================")

def main():
    print("========== 海康威视硬盘与存储状态查询案例 ==========")
    
    set_sdk_init_cfg()
    
    if not Objdll.NET_DVR_Init():
        print("SDK初始化失败，错误码:", Objdll.NET_DVR_GetLastError())
        return
    
    print("SDK初始化成功")
    
    dev_ip = input("请输入设备IP地址 (默认: 192.168.1.64): ").strip()
    if not dev_ip:
        dev_ip = "192.168.1.64"
    
    dev_port = input("请输入设备端口 (默认: 8000): ").strip()
    if not dev_port:
        dev_port = 8000
    else:
        dev_port = int(dev_port)
    
    dev_username = input("请输入用户名 (默认: admin): ").strip()
    if not dev_username:
        dev_username = "admin"
    
    dev_password = input("请输入密码 (默认: admin123): ").strip()
    if not dev_password:
        dev_password = "admin123"
    
    lUserID, deviceInfo = login_device(dev_ip, dev_port, dev_username, dev_password)
    
    if lUserID is not None:
        print("\n设备信息:")
        serial_number = ''.join([chr(b) for b in deviceInfo.struDeviceV30.sSerialNumber if b != 0])
        print("  - 序列号:", serial_number)
        print("  - 设备类型:", deviceInfo.struDeviceV30.byDVRType)
        print("  - 硬盘数量:", deviceInfo.struDeviceV30.byDiskNum)
        
        disk_count = deviceInfo.struDeviceV30.byDiskNum
        if disk_count == 0:
            print("设备不支持硬盘或未配置硬盘")
        else:
            print(f"\n开始查询 {disk_count} 个硬盘的状态...")
            
            disk_statuses = get_all_disk_status(lUserID, disk_count)
            
            if disk_statuses:
                print_all_disk_status(disk_statuses)
                
                for i, disk_status in enumerate(disk_statuses):
                    print_disk_status(disk_status, i)
            else:
                print("无法获取硬盘状态")
            
            workstate = get_device_workstate(lUserID)
            if workstate:
                print("\n设备工作状态中的硬盘信息:")
                for i in range(33):
                    if workstate.byDiskStatic[i] != 0:
                        disk_status = workstate.byDiskStatic[i]
                        print(f"  - 硬盘 {i+1}: 状态={disk_status}")
        
        Objdll.NET_DVR_Logout(lUserID)
        print("登出成功")
    
    Objdll.NET_DVR_Cleanup()
    print("SDK清理完成")

if __name__ == "__main__":
    main()
