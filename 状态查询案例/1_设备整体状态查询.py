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

def get_device_workstate(lUserID):
    dwCommand = 3027
    workstate = NET_DVR_WORKSTATE_V30()
    dwReturnLen = c_uint32(0)
    
    if Objdll.NET_DVR_GetDVRConfig(lUserID, dwCommand, -1, byref(workstate), sizeof(workstate), byref(dwReturnLen)):
        return workstate
    else:
        print("获取设备工作状态失败，错误码:", Objdll.NET_DVR_GetLastError())
        return None

def print_device_workstate(workstate):
    if not workstate:
        return
    
    print("\n========== 设备整体状态信息 ==========")
    
    device_static = workstate.dwDeviceStatic
    print("设备状态:")
    print("  - 设备类型:", device_static & 0xFF)
    print("  - 录像状态:", (device_static >> 8) & 0xFF)
    print("  - 硬盘状态:", (device_static >> 16) & 0xFF)
    print("  - 报警状态:", (device_static >> 24) & 0xFF)
    
    print("\n通道状态:")
    for i in range(64):
        if workstate.byChannelStatic[i] != 0:
            channel_status = workstate.byChannelStatic[i]
            print(f"  - 通道 {i+1}:")
            print(f"    * 信号状态:", "正常" if (channel_status & 0x01) else "异常")
            print(f"    * 录像状态:", "正在录像" if (channel_status & 0x02) else "未录像")
            print(f"    * 运动检测:", "触发" if (channel_status & 0x04) else "未触发")
            print(f"    * 遮挡报警:", "触发" if (channel_status & 0x08) else "未触发")
            print(f"    * 视频丢失:", "丢失" if (channel_status & 0x10) else "正常")
    
    print("\n硬盘状态:")
    for i in range(33):
        if workstate.byDiskStatic[i] != 0:
            disk_status = workstate.byDiskStatic[i]
            print(f"  - 硬盘 {i+1}:")
            print(f"    * 状态:", "正常" if disk_status == 1 else "异常" if disk_status == 2 else "无硬盘" if disk_status == 0 else "未知")
    
    print("\n报警状态:")
    for i in range(16):
        if workstate.byAlarmStatic[i] != 0:
            alarm_status = workstate.byAlarmStatic[i]
            print(f"  - 报警输入 {i+1}:")
            print(f"    * 状态:", "触发" if alarm_status == 1 else "正常")
    
    print("\n网络连接数:", workstate.dwCurLink)
    
    print("\n======================================")

def main():
    print("========== 海康威视设备整体状态查询案例 ==========")
    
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
        print("  - 模拟通道数:", deviceInfo.struDeviceV30.byChanNum)
        print("  - 数字通道数:", deviceInfo.struDeviceV30.byIPChanNum)
        print("  - 硬盘数量:", deviceInfo.struDeviceV30.byDiskNum)
        
        workstate = get_device_workstate(lUserID)
        print_device_workstate(workstate)
        
        Objdll.NET_DVR_Logout(lUserID)
        print("登出成功")
    
    Objdll.NET_DVR_Cleanup()
    print("SDK清理完成")

if __name__ == "__main__":
    main()
