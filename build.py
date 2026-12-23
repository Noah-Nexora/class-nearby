import shutil
import struct
import subprocess
import sys
import zipfile
from pathlib import Path

import qrcode


ROOT = Path(__file__).resolve().parent
RELEASE = ROOT / 'dist' / 'ClassNearby'
RUNTIME = RELEASE / 'runtime'


def build():
    if sys.version_info[:2] != (3, 12) or struct.calcsize('P') != 8:
        raise SystemExit('Build requires Python 3.12 x64 for Windows.')
    windows = Path(__import__('os').environ['SystemRoot'])
    compiler = windows / 'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    if not compiler.is_file():
        raise SystemExit('The Windows .NET Framework C# compiler is missing.')
    installed = Path(sys.base_prefix)
    RUNTIME.mkdir(parents=True, exist_ok=True)
    for pattern in ('python*.dll', 'python*.exe', 'vcruntime*.dll', 'LICENSE.txt'):
        for file in installed.glob(pattern):
            shutil.copy2(file, RUNTIME / file.name)
    ignore_cache = shutil.ignore_patterns('__pycache__', '*.pyc')
    for name in ('DLLs',):
        shutil.copytree(installed / name, RUNTIME / name, dirs_exist_ok=True, ignore=ignore_cache)
    omit = {'site-packages', 'test', 'idlelib', 'turtledemo', 'ensurepip', '__pycache__'}
    with zipfile.ZipFile(RUNTIME / 'python312.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
        for file in (installed / 'Lib').rglob('*.py'):
            relative = file.relative_to(installed / 'Lib')
            if not omit.intersection(relative.parts):
                archive.write(file, relative.as_posix())
    packages = RUNTIME / 'packages'
    package_sources = Path(qrcode.__file__).parent.parent
    packages.mkdir(exist_ok=True)
    for pattern in ('qrcode', 'qrcode-*.dist-info', 'typing_extensions.py',
                    'typing_extensions-*.dist-info', 'png.py', 'pypng-*.dist-info',
                    'colorama', 'colorama-*.dist-info', 'openpyxl', 'openpyxl-*.dist-info',
                    'et_xmlfile', 'et_xmlfile-*.dist-info'):
        for entry in package_sources.glob(pattern):
            if entry.is_dir():
                shutil.copytree(entry, packages / entry.name, dirs_exist_ok=True, ignore=ignore_cache)
            else:
                shutil.copy2(entry, packages / entry.name)
    (RUNTIME / 'python312._pth').write_text('python312.zip\n.\nDLLs\nLib\npackages\n../src\n', encoding='ascii')
    shutil.copytree(ROOT / 'src', RELEASE / 'src', dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns('__pycache__', '*.cs'))
    shutil.copy2(ROOT / 'README.md', RELEASE / 'README.md')
    subprocess.run([str(compiler), '/nologo', '/target:winexe', '/platform:x64', '/codepage:65001',
                    '/reference:System.Windows.Forms.dll', '/reference:System.Drawing.dll',
                    '/reference:System.Web.Extensions.dll', '/out:' + str(RELEASE / 'ClassNearby.exe'),
                    str(ROOT / 'src/Launcher.cs')], check=True)
    with zipfile.ZipFile(ROOT / 'dist' / 'ClassNearby-Windows-x64.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
        for file in sorted(RELEASE.rglob('*')):
            relative = file.relative_to(RELEASE)
            if file.is_file() and relative.parts[0] != 'data' and relative.name != 'startup.log':
                archive.write(file, (Path(RELEASE.name) / relative).as_posix())
    print(RELEASE / 'ClassNearby.exe')


if __name__ == '__main__':
    build()
