@echo off
echo ========================================
echo 猜省份游戏 - 打包脚本
echo ========================================
echo.

echo [1/4] 激活conda环境...
call conda activate game
if %errorlevel% neq 0 (
    echo 错误: 无法激活conda环境 'game'
    echo 请确保已创建该环境: conda create -n game python=3.9
    pause
    exit /b 1
)

echo [2/4] 安装依赖包...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo 错误: 依赖安装失败
    pause
    exit /b 1
)

echo [3/4] 开始打包...
python build_exe.py
if %errorlevel% neq 0 (
    echo 错误: 打包失败
    pause
    exit /b 1
)

echo [4/4] 打包完成！
echo.
echo exe文件位置: dist\猜省份游戏.exe
echo.
echo 按任意键退出...
pause >nul