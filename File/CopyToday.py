'''
日付付きファイル/フォルダを今日の日付で複製する機能

## 概要
- memo_20260101.txt のような形式のファイル名のファイルを  
  日付だけ今日に変更したファイル名で複製する
- 同名のファイルが存在する場合はサフィックスを付けて複製
  memo_20260101_A.txt  
  memo_20261201_A.txt  
  memo_20261201_A_2.txt  
  のように複製される
- 日付部は YYYYMMDD 形式の実在する日付(2000~2099年)を認識する  
  複数ある場合は最初の1つだけを置換する
- 日付部がない名前は複製しない
- フォルダは中身ごと複製する

## 使い方
- py CopyToday.py [files]
  - 指定ファイルを複製
- py CopyToday.py --clip
  - クリップボードにファイルリストが設定されている前提で  
    それらをコピー
'''

from pathlib import Path
import re
import shutil
import sys
import pyperclip
from datetime import datetime
import win32clipboard
import win32con

# 前後が数字でない8桁(長い数字列の一部は日付とみなさない)
DATE_PATTERN = re.compile(r'(?<![0-9])20[0-9]{6}(?![0-9])')

def getClipboardFilesExplorer():
    win32clipboard.OpenClipboard()
    try:
        if win32clipboard.IsClipboardFormatAvailable(win32con.CF_HDROP):
            data = win32clipboard.GetClipboardData(win32con.CF_HDROP)
            return list(data)
        else:
            return []
    finally:
        win32clipboard.CloseClipboard()

def getClipboardFiles():
    sv = getClipboardFilesExplorer()
    if sv:
        return sv
    s = pyperclip.paste()
    # 空行を除き、「パスのコピー」で付く引用符を外す
    lines = (line.strip().strip('"') for line in s.splitlines())
    return [line for line in lines if line]

def replace_date(name: str, today: str):
    '''name 内の最初の日付を today に置換する。日付がなければ None'''
    for m in DATE_PATTERN.finditer(name):
        try:
            datetime.strptime(m.group(), '%Y%m%d')
        except ValueError:
            continue  # 20261399 のような実在しない日付
        return name[:m.start()] + today + name[m.end():]
    return None

def copy_today(f: Path):
    if not f.exists():
        print(f'File not found: {f}')
        return

    today = datetime.now().strftime('%Y%m%d')
    new_name = replace_date(f.name, today)
    if new_name is None:
        print(f'No date in name: {f}')
        return

    new_path = f.parent / new_name
    # サフィックスはファイルなら拡張子の前、フォルダなら末尾に付ける
    if f.is_dir():
        stem, ext = new_name, ''
    else:
        stem, ext = Path(new_name).stem, Path(new_name).suffix
    suffix = 2
    while new_path.exists():
        new_path = f.parent / f'{stem}_{suffix}{ext}'
        suffix += 1

    if f.is_dir():
        shutil.copytree(f, new_path)
    else:
        shutil.copy2(f, new_path)
    print(f'Copied: {f} -> {new_path}')

def main():
    if len(sys.argv) == 2 and sys.argv[1] == '--clip':
        sv = getClipboardFiles()
        if len(sv) < 1:
            print('Invalid clipboard')
            return
        for f in sv:
            copy_today(Path(f))
        return
    else:
        for f in sys.argv[1:]:
            copy_today(Path(f))

if __name__ == '__main__':
    main()
