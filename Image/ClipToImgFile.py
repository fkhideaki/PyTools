from pathlib import Path
import sys
from PIL import Image, ImageGrab


def get_valid_path(dir):
    i = 1
    while True:
        filename = f"{i:03d}.png"
        filepath = dir / filename
        if not filepath.exists():
            break
        i += 1

    return filepath

def save_clip_img(dir):
    '''
    クリップボードに画像が入っていればそれを指定フォルダにpng形式で出力する
    ファイル名は001.png,002.pngのような形式で、存在するファイルを回避して保存する
    '''
    img = ImageGrab.grabclipboard()
    # 画像以外の場合は None やファイルパスのリストが返る
    if not isinstance(img, Image.Image):
        print("No Image")
        return

    filepath = get_valid_path(dir)

    img.save(filepath)
    print(f'Saved {filepath}')

def main():
    outdir = None
    if len(sys.argv) == 2:
        p = Path(sys.argv[1])
        if p.is_dir():
            outdir = p

    if not outdir:
        print('out dir not requested')
        return

    try:
        while True:
            input('Enter to add >>> ')

            save_clip_img(outdir)
    except (KeyboardInterrupt, EOFError):
        print("\nEnd")
    finally:
        pass


if __name__ == "__main__":
    main()
