# -*- mode: python ; coding: utf-8 -*-

import os
import sys
from importlib.util import find_spec
from PyInstaller.utils.hooks import collect_submodules

block_cipher = None

BASE_HIDDENIMPORTS = [
    # Core
    'src.core.scanner',
    'src.core.cache_manager',
    'src.core.history',
    'src.core.image_hash',
    'src.core.preset_manager',
    'src.core.file_lock_checker',
    'src.core.empty_folder_finder',
    'src.core.scan_engine',
    'src.core.result_schema',
    'src.core.result_groups',
    'src.core.scheduler',
    'src.core.operation_queue',
    'src.core.preflight',
    'src.core.quarantine_manager',
    'src.core.selection_rules',
    'src.core.document_hash',
    'src.core.scan_types',
    'src.core.native',
    'pydup_core',

    # UI
    'src.ui.main_window',
    'src.ui.app',
    'src.ui.qt_binding',
    'src.ui.shell',
    'src.ui.shell.fluent_window',
    'src.ui.shell.navigation',
    'src.ui.shell.view_state',
    'src.ui.adapters',
    'src.ui.adapters.settings_binding',
    'src.ui.adapters.legacy_widget_refs',
    'src.ui.theme.fluent_theme',
    'src.ui.theme.native_controls',
    'src.ui.components.status_feedback',
    'src.ui.components.operation_confirm',
    'src.ui.components.result_tree_adapter',
    'src.ui.main_window_parts',
    'src.ui.main_window_parts.schedule_flow',
    'src.ui.app_state',
    'src.ui.contracts',
    'src.ui.design_system',
    'src.ui.design_system.components',
    'src.ui.design_system.components.info_bar',
    'src.ui.design_system.components.data_table',
    'src.ui.design_system.fluent',
    'src.ui.design_system.flow_layout',
    'src.ui.design_system.icons',
    'src.ui.display_labels',
    'PySide6.QtSvg',
    'src.ui.design_system.hidpi',
    'src.ui.design_system.layouts',
    'src.ui.design_system.system_theme',
    'src.ui.design_system.tokens',
    'darkdetect',
    'src.ui.theme',
    'src.ui.empty_folder_dialog',
    'src.ui.pages.scan_page',
    'src.ui.pages.results_page',
    'src.ui.pages.tools_page',
    'src.ui.pages.insights_page',
    'src.ui.pages.settings_page',
    'src.ui.components.results_tree',
    'src.ui.components.sidebar',
    'src.ui.components.toast',
    'src.ui.controllers.scan_controller',
    'src.ui.controllers.ops_controller',
    'src.ui.controllers.scheduler_controller',
    'src.ui.controllers.watch_controller',
    'src.ui.controllers.operation_flow_controller',
    'src.ui.controllers.navigation_controller',
    'src.ui.controllers.results_controller',
    'src.ui.controllers.preview_controller',
    'src.ui.exporting',
    'src.ui.history_messages',
    'src.ui.dialogs.preset_dialog',
    'src.ui.dialogs.exclude_patterns_dialog',
    'src.ui.dialogs.selection_rules_dialog',
    'src.ui.dialogs.preflight_dialog',
    'src.ui.dialogs.operation_log_dialog',
    'src.ui.dialogs.session_compare_dialog',
    'src.ui.dialogs.shortcut_settings_dialog',

    # Utils / third-party
    'src.utils.i18n',
    'imagehash',
    'PIL',
    'send2trash',
    'psutil',
    'sqlite3',
    'uuid',
]


def collect_optional_package(package_name):
    if find_spec(package_name) is None:
        return []
    return [package_name] + collect_submodules(package_name)


PACKAGE_HIDDENIMPORTS = []
for package_name in [
    'src.core.cache_manager',
    'src.core.scanner',
    'src.ui.theme',
    'src.utils.i18n',
    'src.ui.components.results_tree',
    'src.ui.main_window_parts',
    'src.core.native',
]:
    PACKAGE_HIDDENIMPORTS.extend(collect_submodules(package_name))

for package_name in [
    'watchdog',
    'pypdf',
    # Path A: Fluent shell resources (absent-safe — skipped if not installed).
    'qfluentwidgets',
    'qframelesswindow',
]:
    PACKAGE_HIDDENIMPORTS.extend(collect_optional_package(package_name))

HIDDENIMPORTS = sorted(set(BASE_HIDDENIMPORTS + PACKAGE_HIDDENIMPORTS))

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    # QSS and sidebar icons (src/ui/design_system/icons.py)
    datas=[('src/ui/assets', 'src/ui/assets')],
    hiddenimports=HIDDENIMPORTS,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Python Standard Library exclusions (unused)
        'tkinter', 'unittest', 'pydoc', 'pdb',
        # 'bz2', 'lzma', '_bz2', '_lzma', # Standard lib compression - useful
        'curses', 'test', 'turtledemo',
        # 'xmlrpc', 'ftplib', 'smtplib', # Standard lib network - might be used by deps
        # 'tarfile',  # Standard lib archive - definitely used by pkg_resources
        
        # PySide6 Unused Modules (Heavy ones - aggressively exclude)
        'PySide6.QtNetwork',
        'PySide6.QtQml',
        'PySide6.QtQuick',
        'PySide6.QtQuickWidgets',
        'PySide6.QtSensors',
        'PySide6.QtSerialPort',
        'PySide6.QtTest',
        'PySide6.QtWebChannel',
        'PySide6.QtWebEngine',
        'PySide6.QtWebEngineCore',
        'PySide6.QtWebEngineWidgets',
        'PySide6.QtWebSockets',
        'PySide6.Qt3DCore',
        'PySide6.Qt3DInput',
        'PySide6.Qt3DLogic',
        'PySide6.Qt3DRender',
        'PySide6.QtCharts',
        'PySide6.QtDataVisualization',
        'PySide6.QtMultimedia',
        'PySide6.QtMultimediaWidgets',
        'PySide6.QtSql',
        'PySide6.QtBluetooth',
        'PySide6.QtDesigner',
        'PySide6.QtHelp',
        'PySide6.QtLocation',
        'PySide6.QtNfc',
        'PySide6.QtPositioning',
        'PySide6.QtPrintSupport',
        'PySide6.QtRemoteObjects',
        'PySide6.QtScxml',
        'PySide6.QtTextToSpeech',
        'PySide6.QtUiextras',
        'PySide6.QtPdf',
        # NOTE (Path A): QtSvg is REQUIRED by PySide6-Fluent-Widgets icons —
        # do not re-add it to excludes.
        # 'PySide6.QtSvg',
        'PySide6.QtXml',
        'PySide6.QtOpenGL',
        'PySide6.QtOpenGLWidgets',
        
        # Scipy & Numpy exclusions (Keep only fftpack for imagehash if needed, but usually imagehash uses numpy arrays directly)
        # Note: Imagehash needs numpy. If we exclude numpy entirely it will break.
        # We assume basic numpy is needed. Excluding submodules of scipy/numpy is good.
        'scipy.cluster', 
        'scipy.constants', 
        'scipy.integrate', 
        'scipy.interpolate', 
        'scipy.io', 
        'scipy.linalg', 
        'scipy.misc', 
        'scipy.ndimage', 
        'scipy.odr', 
        'scipy.optimize', 
        'scipy.signal', 
        'scipy.sparse', 
        'scipy.spatial', 
        'scipy.special', 
        'scipy.stats',
        'numpy.random',
        'numpy.distutils',
        'numpy.f2py',
        'numpy.f2py.__main__',
        'numpy.f2py.__version__',
        'numpy.f2py._backends',
        'numpy.f2py._backends._backend',
        'numpy.f2py._backends._distutils',
        'numpy.f2py._backends._meson',
        'numpy.f2py._isocbind',
        'numpy.f2py._src_pyf',
        'numpy.f2py.auxfuncs',
        'numpy.f2py.capi_maps',
        'numpy.f2py.cb_rules',
        'numpy.f2py.cfuncs',
        'numpy.f2py.common_rules',
        'numpy.f2py.crackfortran',
        'numpy.f2py.diagnose',
        'numpy.f2py.f2py2e',
        'numpy.f2py.f90mod_rules',
        'numpy.f2py.func2subr',
        'numpy.f2py.rules',
        'numpy.f2py.symbolic',
        'numpy.f2py.use_rules',
        
        # Heavy ML/Data libs (prevent accidental inclusion)
        'torch', 'torchvision', 'torchaudio',
        'matplotlib', 'mpl_toolkits',
        'pandas',
        'cv2', 'opencv-python', 'opencv-python-headless',
        'sklearn', 'scikit-learn',
        'notebook', 'jupyter',
        'ipython',

        # Optional deps/hooks not used by this app
        'sqlalchemy',
        'importlib_resources',
        'importlib_resources.trees',
        'pysqlite2',
        'MySQLdb',
        'psycopg2',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# Python 3.15 abi3t: cryptography _rust.pyd links python3t.dll
# (<prefix>\abi3t-compat), which PyInstaller does not auto-collect.
# Without it the frozen exe dies with "DLL load failed while importing _rust".
_py3t_dll = os.path.join(sys.base_prefix, 'abi3t-compat', 'python3t.dll')
_py3t_dest = 'python3t.dll'
if os.path.isfile(_py3t_dll) and not any(
        (b[0] or '').lower() == _py3t_dest for b in a.binaries):
    a.binaries.append((_py3t_dest, _py3t_dll, 'BINARY'))
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='PyDuplicateFinderPro',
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
    # icon='resources/icon.ico', # Uncomment if icon exists
)
