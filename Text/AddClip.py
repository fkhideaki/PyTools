'''
# AddClip.py

## 概要
クリップボードの内容を指定したファイルに追記するスクリプト。
エンターが押されるたびに、指定されたファイルにクリップボードの内容を追記する。

## Usage
python AddClip.py <file_path>
'''

import sys
import pyperclip


def main():
    if len(sys.argv) != 2:
        print("Usage: python AddClip.py <file_path>")
        sys.exit(1)

    path = sys.argv[1]

    try:
        while True:
            input('Enter to add >>> ')

            text = pyperclip.paste()
            if not text:
                continue

            text = text.replace("\r\n", "\n")
            if not text.endswith("\n"):
                text += "\n"

            try:
                with open(path, "a", encoding="utf-8") as f:
                    f.write(text)
            except OSError as e:
                print(f"Failed: {e}")
                continue
    except (KeyboardInterrupt, EOFError):
        print("\nEnd")
    finally:
        pass


if __name__ == "__main__":
    main()
