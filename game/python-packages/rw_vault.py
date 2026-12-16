"""Real World's single, per-user Windows Credential Manager entry.

No automatic reads on import, credential enumeration, or fallback files.
"""
import os
import re

_TARGET = "RealWorld-Public/OpenAI"
_GENERIC = 1
_LOCAL_MACHINE = 2
_NOT_FOUND = 1168
_ERROR = "Windows 자격 증명 관리자에 접근할 수 없어요."
_INVALID = "저장할 수 없는 API 키 형식이에요."
_KEY = re.compile(r"sk-[a-zA-Z0-9_-]{16,500}")


if os.name == "nt":
    import ctypes as ct
    from ctypes import wintypes as wt

    class _Credential(ct.Structure):
        _fields_ = [
            ("Flags", wt.DWORD), ("Type", wt.DWORD),
            ("TargetName", wt.LPWSTR), ("Comment", wt.LPWSTR),
            ("LastWritten", wt.FILETIME), ("CredentialBlobSize", wt.DWORD),
            ("CredentialBlob", ct.POINTER(ct.c_ubyte)), ("Persist", wt.DWORD),
            ("AttributeCount", wt.DWORD), ("Attributes", ct.c_void_p),
            ("TargetAlias", wt.LPWSTR), ("UserName", wt.LPWSTR),
        ]

    _Ptr = ct.POINTER(_Credential)


def _api():
    if os.name != "nt":
        raise OSError("API 키 저장은 Windows에서만 지원합니다.")
    try:
        api = ct.WinDLL("Advapi32.dll", use_last_error=True, winmode=0x800)
        api.CredReadW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, ct.POINTER(_Ptr)]
        api.CredReadW.restype = wt.BOOL
        api.CredWriteW.argtypes = [_Ptr, wt.DWORD]
        api.CredWriteW.restype = wt.BOOL
        api.CredDeleteW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD]
        api.CredDeleteW.restype = wt.BOOL
        api.CredFree.argtypes = [ct.c_void_p]
        api.CredFree.restype = None
        return api
    except (OSError, AttributeError):
        raise OSError(_ERROR) from None


def load():
    api = _api()
    entry = _Ptr()
    if not api.CredReadW(_TARGET, _GENERIC, 0, ct.byref(entry)):
        if ct.get_last_error() == _NOT_FOUND:
            return ""
        raise OSError(_ERROR)
    try:
        size = entry.contents.CredentialBlobSize
        data = entry.contents.CredentialBlob
        if not data or not 19 <= size <= 503:
            raise OSError(_INVALID)
        try:
            key = ct.string_at(data,size).decode("ascii", errors="replace")
            if not _KEY.fullmatch(key):
                raise OSError(_INVALID)
            return key
        finally:
            ct.memset(data, 0, size)
    finally:
        api.CredFree(entry)


def save(key):
    if not isinstance(key,str) or not _KEY.fullmatch(key):
        raise OSError(_INVALID)
    api = _api()
    data = (ct.c_ubyte * len(key)).from_buffer_copy(key.encode("ascii"))
    try:
        entry = _Credential(Type=_GENERIC, TargetName=_TARGET, UserName="Real World",
                            CredentialBlob=data, CredentialBlobSize=len(data),
                            Persist=_LOCAL_MACHINE)
        if not api.CredWriteW(ct.byref(entry),0):
            raise OSError(_ERROR)
    finally:
        ct.memset(data, 0, len(data))


def forget():
    api = _api()
    if not api.CredDeleteW(_TARGET,_GENERIC,0) and ct.get_last_error() != _NOT_FOUND:
        raise OSError(_ERROR)
