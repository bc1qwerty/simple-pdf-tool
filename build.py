"""PyInstaller build script — single exe"""
import PyInstaller.__main__
import os

script_dir = os.path.dirname(os.path.abspath(__file__))

icon_path = os.path.join(script_dir, "icon.ico")

PyInstaller.__main__.run([
    os.path.join(script_dir, "pdf_tool.py"),
    "--onefile",
    "--windowed",
    "--name", "SimplePDFTool",
    "--noconfirm",
    "--clean",
    "--icon", icon_path,
    "--add-data", f"{os.path.join(script_dir, 'icon.png')}{os.pathsep}.",
    "--collect-all", "customtkinter",
])
