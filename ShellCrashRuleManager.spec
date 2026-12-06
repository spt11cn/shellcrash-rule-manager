# -*- mode: python ; coding: utf-8 -*-
# 打包脚本：pyinstaller --noconfirm --clean ShellCrashRuleManager.spec
# 启动画面用 PyInstaller 的 Splash（Tcl/Tk 画布），只支持一行文字，
# 所以进度条用等宽字体 Consolas 的方块字符拼成：█ 已完成 / ░ 未完成。
# Consolas 15pt 每个字符 11px，20 格 + "   0%" 共 275px，(560-275)/2 = 142，
# 保证任何百分比下文字宽度都不变、位置不抖动。
from PyInstaller.utils.hooks import collect_submodules, collect_all

# --- 启动画面：修位置 + 解压阶段也显示进度 ---
import PyInstaller.building.splash_templates as _st

# 1) 定位：override-redirect 窗口在映射前的 geometry 请求会丢，先 update idletasks 再设。
_st.position_window_on_top = """
wm overrideredirect . 1
update idletasks
wm geometry . ${image_width}x${image_height}+${x_position}+${y_position}
update
wm attributes . -topmost 1
raise .
"""

# 2) 进度：PyInstaller 解压时会把当前文件名塞进这行文字，这里改成按「已解压文件数」
#    估算进度（85% 封顶）；Python 启动后发来的带 % 的文字原样显示，由程序接着推进。
_st.image_script = _st.image_script.replace(
    "$canvas itemconfigure $tag -text $var",
    '''if {[string match "*%*" $var]} {
    $canvas itemconfigure $tag -text $var
    } else {
    if {![info exists ::sc_files]} { set ::sc_files 0 }
    incr ::sc_files
    set p [expr {int(85.0 * $::sc_files / ($::sc_files + 40.0))}]
    set f [expr {$p * 20 / 100}]
    set bar [string repeat "█" $f][string repeat "░" [expr {20 - $f}]]
    $canvas itemconfigure $tag -text "$bar [format %3d $p]%"
    }''')
# --- 修正结束 ---


datas = [('app.ico', '.')]
binaries = []
hiddenimports = ['paramiko', 'webview.platforms.edgechromium']
hiddenimports += collect_submodules('paramiko')
tmp_ret = collect_all('webview')
datas += tmp_ret[0]
binaries += tmp_ret[1]
hiddenimports += tmp_ret[2]

a = Analysis(
    ['gui_app.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

splash = Splash(
    'splash.png',
    binaries=a.binaries,
    datas=a.datas,
    text_pos=(142, 268),
    text_size=15,
    text_font='Consolas',
    text_color='#3b82f6',
    text_default='░░░░░░░░░░░░░░░░░░░░   0%',
    minify_script=True,
    always_on_top=True,
    center='primary',
)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    splash,
    splash.binaries,
    [],
    name='ShellCrashRuleManager',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['app.ico'],
)
