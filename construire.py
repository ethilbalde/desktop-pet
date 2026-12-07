"""Construit Desktop Pet :
  dist/DesktopPet.exe          version portable (un seul fichier)
  dist/DesktopPet/             version dossier (pour l'installateur)
  dist/DesktopPet_Setup.exe    l'installateur (Inno Setup 6)
  dist/SHA256.txt              les empreintes a coller dans les notes de version
Prerequis : Python + "pip install pyinstaller pillow", et Inno Setup 6 (gratuit).
Lancer : python construire.py   (ou double-clic sur construire_exe.bat)"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, 'dist')
SRC = os.path.join(HERE, 'araignee.py')
EXCL = ['numpy', 'PIL.ImageQt', 'PIL.ImageTk', 'unittest', 'pydoc', 'doctest']

VERSION_INFO = """VSVersionInfo(
  ffi=FixedFileInfo(filevers=({a}, {b}, {c}, 0), prodvers=({a}, {b}, {c}, 0), mask=0x3f, flags=0x0, OS=0x40004,
                    fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('040C04B0', [
      StringStruct('CompanyName', 'ethilbalde'),
      StringStruct('FileDescription', 'Desktop Pet - un animal de compagnie sur ton bureau'),
      StringStruct('FileVersion', '{v}'),
      StringStruct('InternalName', 'DesktopPet'),
      StringStruct('LegalCopyright', 'Licence MIT - github.com/ethilbalde/desktop-pet'),
      StringStruct('OriginalFilename', 'DesktopPet.exe'),
      StringStruct('ProductName', 'Desktop Pet'),
      StringStruct('ProductVersion', '{v}')])]),
    VarFileInfo([VarStruct('Translation', [1036, 1200])])
  ]
)
"""


def iscc_path():
    for p in (os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Programs', 'Inno Setup 6', 'ISCC.exe'),
              os.path.join(os.environ.get('ProgramFiles(x86)', ''), 'Inno Setup 6', 'ISCC.exe'),
              os.path.join(os.environ.get('ProgramFiles', ''), 'Inno Setup 6', 'ISCC.exe')):
        if os.path.exists(p):
            return p
    return None


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 20), b''):
            h.update(blk)
    return h.hexdigest()


def main():
    src = open(SRC, encoding='utf-8').read()
    ver = re.search(r"^VERSION = '([0-9.]+)'", src, re.M).group(1)
    a, b, c = (ver.split('.') + ['0', '0'])[:3]
    print('Desktop Pet v' + ver)
    # PyInstaller n'aime pas construire depuis un autre disque que celui du dossier temporaire : on travaille dans %TEMP%
    work = os.path.join(tempfile.gettempdir(), 'desktoppet_build')
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    shutil.copy2(SRC, os.path.join(work, 'araignee.py'))
    with open(os.path.join(work, 'version_info.txt'), 'w', encoding='utf-8') as f:
        f.write(VERSION_INFO.format(a=a, b=b, c=c, v=ver))
    base = [sys.executable, '-m', 'PyInstaller', '--noconfirm', '--noconsole', '--name', 'DesktopPet',
            '--version-file', 'version_info.txt'] + sum((['--exclude-module', m] for m in EXCL), [])
    for mode in ('--onefile', '--onedir'):
        print('PyInstaller', mode, '...')
        subprocess.run(base + [mode, '--distpath', os.path.join(work, 'dist' + mode[2:]), '--workpath', os.path.join(work, 'build' + mode[2:]),
                               'araignee.py'], cwd=work, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.makedirs(DIST, exist_ok=True)
    shutil.copy2(os.path.join(work, 'distonefile', 'DesktopPet.exe'), os.path.join(DIST, 'DesktopPet.exe'))
    shutil.rmtree(os.path.join(DIST, 'DesktopPet'), ignore_errors=True)
    shutil.copytree(os.path.join(work, 'distonedir', 'DesktopPet'), os.path.join(DIST, 'DesktopPet'))
    iscc = iscc_path()
    if iscc is None:
        print('Inno Setup 6 introuvable : pas d installateur (https://jrsoftware.org/isdl.php)')
    else:
        print('Inno Setup ...')
        subprocess.run([iscc, '/Q', '/DAppVer=' + ver, os.path.join(HERE, 'installer', 'DesktopPet.iss')], check=True)
    lines = []
    for name in ('DesktopPet.exe', 'DesktopPet_Setup.exe'):
        p = os.path.join(DIST, name)
        if os.path.exists(p):
            lines.append('%s  %s' % (sha256(p), name))
    with open(os.path.join(DIST, 'SHA256.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    print('Termine : dossier dist')


if __name__ == '__main__':
    main()
