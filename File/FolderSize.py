"""このスクリプトがあるフォルダの総データ量を表示する。Enterで再計算。"""
import os


def get_folder_size(path):
    """フォルダ内(サブフォルダ含む)の総バイト数と、読み取れなかった件数を返す"""
    total = 0
    errors = 0
    stack = [path]

    while stack:
        current = stack.pop()
        try:
            with os.scandir(current) as entries:
                for entry in entries:
                    try:
                        # リンク先はたどらない(二重計上と無限ループを防ぐ)
                        if entry.is_dir(follow_symlinks=False):
                            # Windowsのジャンクションも除外(Python 3.12以降で判定可能)
                            if not getattr(entry, "is_junction", lambda: False)():
                                stack.append(entry.path)
                        elif entry.is_file(follow_symlinks=False):
                            total += entry.stat(follow_symlinks=False).st_size
                    except OSError:
                        errors += 1
        except OSError:
            errors += 1

    return total, errors


def format_size(size):
    """バイト数を GB / MB / KB / B の表記に変換する(1KB = 1024B)"""
    for unit, factor in (("GB", 1024 ** 3), ("MB", 1024 ** 2), ("KB", 1024)):
        if size >= factor:
            return f"{size / factor:.3f}{unit}"
    return f"{size}B"


def main():
    folder = os.path.dirname(os.path.abspath(__file__))
    print(f"フォルダ: {folder}")

    try:
        while True:
            total, errors = get_folder_size(folder)
            print(f"{format_size(total)}")
            if errors:
                print(f"※読み取れなかった項目: {errors}件(合計に含まれていません)")
            input("\n>>> ")
    except (KeyboardInterrupt, EOFError):
        print("\n終了します。")


if __name__ == "__main__":
    main()
