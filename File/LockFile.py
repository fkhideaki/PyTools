"""
指定したファイルをロックし、他のソフトから上書きできないようにする
Windows専用

使い方: python LockFile.py test.txt
"""
import ctypes
import os
import sys
from ctypes import wintypes
from pathlib import Path

GENERIC_READ = 0x80000000
FILE_SHARE_READ = 0x00000001  # 他のプロセスには読み取りだけを許可する
OPEN_EXISTING = 3
FILE_ATTRIBUTE_NORMAL = 0x00000080
INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value
ERROR_SHARING_VIOLATION = 32


def lock_file(path):
    """ファイルを開いてロックし、(kernel32, ハンドル) を返す"""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateFileW.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    ]
    kernel32.CreateFileW.restype = wintypes.HANDLE
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL

    # 共有モードに書き込み・削除を含めないことで、それらを拒否する
    handle = kernel32.CreateFileW(
        str(path), GENERIC_READ, FILE_SHARE_READ, None,
        OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, None,
    )
    if handle == INVALID_HANDLE_VALUE:
        raise ctypes.WinError(ctypes.get_last_error())
    return kernel32, handle


def main():
    if len(sys.argv) != 2:
        print("使い方: python LockFile.py <ファイル名>")
        return 1

    if os.name != "nt":
        print("エラー: このプログラムはWindows専用です。")
        return 1

    path = Path(sys.argv[1]).absolute()
    if not path.is_file():
        print(f"エラー: ファイルが見つかりません: {path}")
        return 1

    try:
        kernel32, handle = lock_file(path)
    except OSError as e:
        if e.winerror == ERROR_SHARING_VIOLATION:
            print("エラー: 他のプログラムがこのファイルを使用中のため、ロックできません。")
        else:
            print(f"エラー: ロックに失敗しました: {e}")
        return 1

    print("")

    try:
        print(f"Locking: {path}")
        input(">>> ")
    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        kernel32.CloseHandle(handle)
    return 0


if __name__ == "__main__":
    sys.exit(main())
