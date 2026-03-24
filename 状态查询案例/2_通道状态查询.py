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

def get_channel_workstate(lUserID, channel):
    dwCommand = 3027
    workstate = NET_DVR_WORKSTATE_V30()
    dwReturnLen = c_uint32(0)
    
    if Objdll.NET_DVR_GetDVRConfig(lUserID, dwCommand, -1, byref(workstate), sizeof(workstate), byref(dwReturnLen)):
        if channel < 64:
            return workstate.byChannelStatic[channel]
    return None

def find_recording_files(lUserID, channel, start_time, end_time):
    # 文件类型: 0xff-所有类型, 0-定时录像, 1-移动侦测, 2-报警录像, 3-报警|移动侦测, 4-报警&移动侦测, 5-命令触发, 6-手动录像
    dwFileType = 0xff
    lFindHandle = Objdll.NET_DVR_FindFile(lUserID, channel, dwFileType, byref(start_time), byref(end_time))
    if lFindHandle < 0:
        print("查找录像文件失败，错误码:", Objdll.NET_DVR_GetLastError())
        return []
    
    files = []
    find_data = NET_DVR_FINDDATA_V30()
    
    while True:
        result = Objdll.NET_DVR_FindNextFile_V30(lFindHandle, byref(find_data))
        if result == 1000:  # NET_DVR_FILE_SUCCESS
            try:
                filename = find_data.sFileName.decode('gbk').rstrip('\x00')
            except:
                filename = str(find_data.sFileName)
            file_info = {
                'filename': filename,
                'file_type': find_data.byFileType,
                'locked': find_data.byLocked,
                'start_time': find_data.struStartTime,
                'end_time': find_data.struStopTime,
                'file_size': find_data.dwFileSize,
                'channel': find_data.byChannel,
                'rec_type': find_data.byRecType
            }
            files.append(file_info)
        elif result == 1001:  # NET_DVR_FILE_NOFIND
            break
        elif result == 1002:  # NET_DVR_ISFINDING
            continue
        else:
            break
    
    Objdll.NET_DVR_FindClose(lFindHandle)
    return files

def print_channel_status(lUserID, channel, channel_index):
    print(f"\n========== 通道 {channel_index} 状态信息 ==========")
    
    channel_status = get_channel_workstate(lUserID, channel)
    if channel_status is None:
        print("无法获取通道状态")
        return
    
    print("通道状态:")
    print(f"  - 信号状态:", "正常" if (channel_status & 0x01) else "异常")
    print(f"  - 录像状态:", "正在录像" if (channel_status & 0x02) else "未录像")
    print(f"  - 运动检测:", "触发" if (channel_status & 0x04) else "未触发")
    print(f"  - 遮挡报警:", "触发" if (channel_status & 0x08) else "未触发")
    print(f"  - 视频丢失:", "丢失" if (channel_status & 0x10) else "正常")
    print(f"  - 硬盘满:", "已满" if (channel_status & 0x20) else "未满")
    
    from datetime import datetime, timedelta
    end_time = datetime.now()
    start_time = end_time - timedelta(hours=24)
    
    time_start = NET_DVR_TIME()
    time_start.dwYear = start_time.year
    time_start.dwMonth = start_time.month
    time_start.dwDay = start_time.day
    time_start.dwHour = start_time.hour
    time_start.dwMinute = start_time.minute
    time_start.dwSecond = start_time.second
    
    time_end = NET_DVR_TIME()
    time_end.dwYear = end_time.year
    time_end.dwMonth = end_time.month
    time_end.dwDay = end_time.day
    time_end.dwHour = end_time.hour
    time_end.dwMinute = end_time.minute
    time_end.dwSecond = end_time.second
    
    print(f"\n查询最近24小时的录像文件...")
    files = find_recording_files(lUserID, channel, time_start, time_end)
    
    if files:
        print(f"找到 {len(files)} 个录像文件:")
        for i, file_info in enumerate(files[:10], 1):
            print(f"  文件 {i}:")
            print(f"    * 文件名: {file_info['filename']}")
            print(f"    * 开始时间: {file_info['start_time'].dwYear:04d}-{file_info['start_time'].dwMonth:02d}-{file_info['start_time'].dwDay:02d} {file_info['start_time'].dwHour:02d}:{file_info['start_time'].dwMinute:02d}:{file_info['start_time'].dwSecond:02d}")
            print(f"    * 结束时间: {file_info['end_time'].dwYear:04d}-{file_info['end_time'].dwMonth:02d}-{file_info['end_time'].dwDay:02d} {file_info['end_time'].dwHour:02d}:{file_info['end_time'].dwMinute:02d}:{file_info['end_time'].dwSecond:02d}")
            print(f"    * 文件大小: {file_info['file_size']} 字节")
            print(f"    * 录像类型: {file_info['rec_type']}")
            print(f"    * 是否锁定: {'是' if file_info['locked'] else '否'}")
        
        if len(files) > 10:
            print(f"  ... 还有 {len(files) - 10} 个文件未显示")
    else:
        print("未找到录像文件")
    
    print("======================================")

def main():
    print("========== 海康威视通道（摄像头）状态查询案例 ==========")
    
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
        print("  - 模拟通道数:", deviceInfo.struDeviceV30.byChanNum)
        print("  - 数字通道数:", deviceInfo.struDeviceV30.byIPChanNum)
        print("  - 起始通道号:", deviceInfo.struDeviceV30.byStartChan)
        
        total_channels = deviceInfo.struDeviceV30.byChanNum + deviceInfo.struDeviceV30.byIPChanNum
        start_channel = deviceInfo.struDeviceV30.byStartChan
        
        print(f"\n总通道数: {total_channels}")
        
        channel_input = input(f"\n请输入要查询的通道号 (1-{total_channels}, 默认查询所有通道): ").strip()
        
        if not channel_input:
            for i in range(total_channels):
                channel = start_channel + i
                print_channel_status(lUserID, channel, i + 1)
        else:
            try:
                channel_num = int(channel_input)
                if 1 <= channel_num <= total_channels:
                    channel = start_channel + channel_num - 1
                    print_channel_status(lUserID, channel, channel_num)
                else:
                    print(f"通道号超出范围，请输入1-{total_channels}之间的数字")
            except ValueError:
                print("输入无效，请输入数字")
        
        Objdll.NET_DVR_Logout(lUserID)
        print("登出成功")
    
    Objdll.NET_DVR_Cleanup()
    print("SDK清理完成")

if __name__ == "__main__":
    main()
