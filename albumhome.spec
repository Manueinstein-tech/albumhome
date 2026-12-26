# pyinstaller albumhome.spec
import sys
from PyInstaller.utils.hooks import collect_all

datas, binaries, hidden = collect_all("pillow_heif")
a = Analysis(["app.py"], datas=datas + [("web", "web")], binaries=binaries, hiddenimports=hidden + ["tkinter", "tkinter.filedialog"], excludes=["numpy"])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, name="AlbumHome", console=False, upx=False,
          icon="web/icon.ico" if sys.platform == "win32" else None)
