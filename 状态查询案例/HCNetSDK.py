# coding=utf-8

import ctypes
import sys
from ctypes import *

if 'linux' in sys.platform:
    fun_ctype = CFUNCTYPE
else:
    fun_ctype = WINFUNCTYPE

class NET_DVR_DEVICEINFO_V30(ctypes.Structure):
    _fields_ = [
        ("sSerialNumber", c_byte * 48),
        ("byAlarmInPortNum", c_byte),
        ("byAlarmOutPortNum", c_byte),
        ("byDiskNum", c_byte),
        ("byDVRType", c_byte),
        ("byChanNum", c_byte),
        ("byStartChan", c_byte),
        ("byAudioChanNum", c_byte),
        ("byIPChanNum", c_byte),
        ("byZeroChanNum", c_byte),
        ("byMainProto", c_byte),
        ("bySubProto", c_byte),
        ("bySupport", c_byte),
        ("bySupport1", c_byte),
        ("bySupport2", c_byte),
        ("wDevType", c_uint16),
        ("bySupport3", c_byte),
        ("byMultiStreamProto", c_byte),
        ("byStartDChan", c_byte),
        ("byStartDTalkChan", c_byte),
        ("byHighDChanNum", c_byte),
        ("bySupport4", c_byte),
        ("byLanguageType", c_byte),
        ("byVoiceInChanNum", c_byte),
        ("byStartVoiceInChanNo", c_byte),
        ("bySupport5", c_byte),
        ("bySupport6", c_byte),
        ("byMirrorChanNum", c_byte),
        ("wStartMirrorChanNo", c_uint16),
        ("bySupport7", c_byte),
        ("byRes2", c_byte)]

class NET_DVR_DEVICEINFO_V40(ctypes.Structure):
    _fields_ = [
        ('struDeviceV30', NET_DVR_DEVICEINFO_V30),
        ('bySupportLock', c_byte),
        ('byRetryLoginTime', c_byte),
        ('byPasswordLevel', c_byte),
        ('byProxyType', c_byte),
        ('dwSurplusLockTime', c_uint32),
        ('byCharEncodeType', c_byte),
        ('bySupportDev5', c_byte),
        ('bySupport', c_byte),
        ('byLoginMode', c_byte),
        ('dwOEMCode', c_uint32),
        ('iResidualValidity', c_uint32),
        ('byResidualValidity', c_byte),
        ('bySingleStartDTalkChan', c_byte),
        ('bySingleDTalkChanNums', c_byte),
        ('byPassWordResetLevel', c_byte),
        ('bySupportStreamEncrypt', c_byte),
        ('byMarketType', c_byte),
        ('byRes2', c_byte * 238)]

class NET_DVR_USER_LOGIN_INFO(Structure):
    _fields_ = [
        ("sDeviceAddress", c_char * 129),
        ("byUseTransport", c_byte),
        ("wPort", c_uint16),
        ("sUserName", c_char * 64),
        ("sPassword", c_char * 64),
        ("cbLoginResult", c_void_p),
        ("pUser", c_void_p),
        ("bUseAsynLogin", c_uint32),
        ("byProxyType", c_byte),
        ("byUseUTCTime", c_byte),
        ("byLoginMode", c_byte),
        ("byHttps", c_byte),
        ("iProxyID", c_uint32),
        ("byVerifyMode", c_byte),
        ("byRes2", c_byte * 119)]

class NET_DVR_LOCAL_SDK_PATH(Structure):
    _fields_ = [
        ('sPath', c_char * 256),
        ('byRes', c_byte * 128)]

class NET_DVR_WORKSTATE_V30(ctypes.Structure):
    _fields_ = [
        ("dwDeviceStatic", c_uint32),
        ("byChannelStatic", c_byte * 64),
        ("byAlarmStatic", c_byte * 16),
        ("struRecordStatic", c_byte * 64),
        ("byDiskStatic", c_byte * 33),
        ("dwBitRate", c_uint32 * 64),
        ("byIPStatic", c_byte * 64),
        ("dwCurLink", c_uint32),
        ("byRes1", c_byte * 4)]

class NET_DVR_DISKCTRL(ctypes.Structure):
    _fields_ = [
        ("dwSize", c_uint32),
        ("byDiskNumber", c_byte),
        ("byMode", c_byte),
        ("byRes", c_byte * 2)]

class NET_DVR_HARDDISK_STATUS(ctypes.Structure):
    _fields_ = [
        ("dwSize", c_uint32),
        ("byVolume", c_byte),
        ("byStatus", c_byte),
        ("byMode", c_byte),
        ("byRes", c_byte),
        ("dwCapacity", c_uint32),
        ("dwFreeSpace", c_uint32),
        ("dwSectorSize", c_uint32),
        ("byRes1", c_byte * 4)]

class NET_DVR_TIME(ctypes.Structure):
    _fields_ = [
        ("dwYear", c_uint32),
        ("dwMonth", c_uint32),
        ("dwDay", c_uint32),
        ("dwHour", c_uint32),
        ("dwMinute", c_uint32),
        ("dwSecond", c_uint32)]

class NET_DVR_FINDDATA_V30(ctypes.Structure):
    _fields_ = [
        ("sFileName", c_char * 100),
        ("byFileType", c_byte),
        ("byLocked", c_byte),
        ("struStartTime", NET_DVR_TIME),
        ("struStopTime", NET_DVR_TIME),
        ("dwFileSize", c_uint32),
        ("byChannel", c_byte),
        ("byRes1", c_byte * 3),
        ("byDriveNo", c_byte),
        ("byRes2", c_byte * 7),
        ("byRecType", c_byte),
        ("byRes3", c_byte * 3),
        ("byStartRecType", c_byte),
        ("byRes4", c_byte * 3),
        ("byEndRecType", c_byte),
        ("byRes5", c_byte * 3),
        ("bySpecialEvent", c_byte),
        ("byRes6", c_byte * 3),
        ("byStreamID", c_byte),
        ("byRes7", c_byte * 3),
        ("byRes", c_byte * 32)]

import os

def get_dll_path():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    sdk_root = os.path.dirname(current_dir)
    dll_path = os.path.join(sdk_root, "库文件", "HCNetSDK.dll")
    if os.path.exists(dll_path):
        return dll_path
    
    if os.path.exists("HCNetSDK.dll"):
        return "HCNetSDK.dll"
    
    try:
        import ctypes.util
        dll_path = ctypes.util.find_library("HCNetSDK")
        if dll_path:
            return dll_path
    except:
        pass
    
    return None

dll_path = get_dll_path()
Objdll = None

if dll_path and os.path.exists(dll_path):
    try:
        Objdll = windll.LoadLibrary(dll_path)
        print(f"成功加载HCNetSDK.dll: {dll_path}")
    except Exception as e:
        print(f"加载HCNetSDK.dll失败: {e}")
        print(f"尝试路径: {dll_path}")
        Objdll = None
else:
    print("错误: 找不到HCNetSDK.dll文件")
    print("请确保:")
    print("  1. 将HCNetSDK.dll放在当前目录")
    print("  2. 或在SDK的'库文件'目录中")
    print(f"  3. 当前查找路径: {dll_path if dll_path else 'None'}")

if Objdll:
    Objdll.NET_DVR_Init.restype = c_bool
    Objdll.NET_DVR_Init.argtypes = []
    
    Objdll.NET_DVR_Cleanup.restype = c_bool
    Objdll.NET_DVR_Cleanup.argtypes = []
    
    Objdll.NET_DVR_Login_V40.restype = c_long
    Objdll.NET_DVR_Login_V40.argtypes = [POINTER(NET_DVR_USER_LOGIN_INFO), POINTER(NET_DVR_DEVICEINFO_V40)]
    
    Objdll.NET_DVR_Login_V30.restype = c_long
    Objdll.NET_DVR_Login_V30.argtypes = [c_char_p, c_uint16, c_char_p, c_char_p, POINTER(NET_DVR_DEVICEINFO_V30)]
    
    Objdll.NET_DVR_Logout.restype = c_bool
    Objdll.NET_DVR_Logout.argtypes = [c_long]
    
    Objdll.NET_DVR_SetSDKInitCfg.restype = c_bool
    Objdll.NET_DVR_SetSDKInitCfg.argtypes = [c_uint32, c_void_p]
    
    Objdll.NET_DVR_GetLastError.restype = c_uint32
    Objdll.NET_DVR_GetLastError.argtypes = []
    
    Objdll.NET_DVR_GetDVRConfig.restype = c_bool
    Objdll.NET_DVR_GetDVRConfig.argtypes = [c_long, c_uint32, c_long, c_void_p, c_uint32, POINTER(c_uint32)]
    
    Objdll.NET_DVR_SetDVRConfig.restype = c_bool
    Objdll.NET_DVR_SetDVRConfig.argtypes = [c_long, c_uint32, c_long, c_void_p, c_uint32]
    
    Objdll.NET_DVR_FindFile.restype = c_long
    Objdll.NET_DVR_FindFile.argtypes = [c_long, c_long, c_uint32, POINTER(NET_DVR_TIME), POINTER(NET_DVR_TIME)]
    
    Objdll.NET_DVR_FindNextFile_V30.restype = c_long
    Objdll.NET_DVR_FindNextFile_V30.argtypes = [c_long, POINTER(NET_DVR_FINDDATA_V30)]
    
    Objdll.NET_DVR_FindClose.restype = c_bool
    Objdll.NET_DVR_FindClose.argtypes = [c_long]
