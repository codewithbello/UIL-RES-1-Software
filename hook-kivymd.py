# hook-kivymd.py
from PyInstaller.utils.hooks import collect_data_files

# Collect all data files from kivymd
datas = collect_data_files('kivymd')

hiddenimports = [
    'kivymd.icon_definitions',
    'kivymd._version',
    'kivymd.font_definitions',
    'kivymd.material_resources',
]