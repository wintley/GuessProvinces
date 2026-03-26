import PyInstaller.__main__
import os
import sys

def build_exe():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    script_path = os.path.join(current_dir, 'guessgame.py')
    
    PyInstaller.__main__.run([
        '--name=猜省份游戏',
        '--onefile',
        '--windowed',
        '--clean',
        '--noconfirm',
        '--icon=NONE',
        script_path
    ])
    
    print("\n打包完成！")
    print("exe文件位于 dist/猜省份游戏.exe")

if __name__ == "__main__":
    build_exe()