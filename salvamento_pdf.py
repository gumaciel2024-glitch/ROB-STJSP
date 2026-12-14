"""Local-only fallback for browser downloads. Never selects an old or unrelated PDF."""
import ctypes
from ctypes import wintypes
from pathlib import Path
import re
import shutil
import unicodedata
import uuid
import json
import os
from pypdf import PdfReader

def _norm(s):
    return " ".join("".join(c for c in unicodedata.normalize("NFKD",s.casefold()) if not unicodedata.combining(c)).split())

def _folders():
    folders={Path.home()/"Downloads"}
    # Windows Known Folder: honors redirected Downloads.
    try:
        guid=(ctypes.c_ubyte*16).from_buffer_copy(uuid.UUID("374DE290-123F-4565-9164-39C4925E467B").bytes_le)
        ptr=ctypes.c_wchar_p()
        if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(guid),0,None,ctypes.byref(ptr))==0:
            try:
                if ptr.value:
                    folders.add(Path(ptr.value))
            finally:
                ctypes.windll.ole32.CoTaskMemFree(ptr)
    except Exception:
        pass
    # Read only the download directory setting, never credentials or history.
    root=Path(os.environ.get("LOCALAPPDATA",str(Path.home()/"AppData"/"Local")))/"Microsoft"/"Edge"/"User Data"
    for pref in root.glob("*/Preferences"):
        try:
            setting=json.loads(pref.read_text(encoding="utf-8")).get("download",{}).get("default_directory")
            if isinstance(setting,str) and Path(setting).is_absolute():
                folders.add(Path(setting))
        except (OSError,ValueError,AttributeError):
            pass
    return {p.resolve() for p in folders if p.is_dir()}

class observar_downloads:
    def __init__(self,expected,destination,titulo="certidao de impossibilidade de protocolo",processo=None):
        self.expected=expected
        self.titulo=titulo
        self.processo=processo
        self.destination=destination
        self.folders=_folders()
        self.baseline=self._files()
        self.previous={}
    def _files(self):
        files={}
        for folder in self.folders:
            try:
                for p in folder.glob("*.pdf"):
                    try:
                        s=p.stat()
                        if p.is_file():
                            files[p.resolve()]=(s.st_size,s.st_mtime_ns)
                    except OSError:
                        pass
            except OSError:
                pass
        return files
    def concluir(self):
        current=self._files()
        matches=[]
        for p,state in current.items():
            if p in self.baseline or p==self.destination or self.previous.get(p)!=state or not state[0]:
                continue
            try:
                with p.open("rb") as stream:
                    if stream.read(5)!=b"%PDF-":
                        continue
                    stream.seek(0)
                    reader=PdfReader(stream)
                    text=" ".join(page.extract_text() or "" for page in reader.pages)
                if self.titulo not in _norm(text):
                    continue
                docs=re.findall(r"(?<!\d)(?:\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}|\d{3}\.\d{3}\.\d{3}-\d{2}|\d{14}|\d{11})(?!\d)",text)
                if not any(re.sub(r"\D","",d)==self.expected for d in docs):
                    continue
                if self.processo:
                    pattern=r"(?<![0-9])"+r"[.\-/\s]*".join(re.escape(d) for d in self.processo)+r"(?![0-9])"
                    if not re.search(pattern,text):
                        continue
                s=p.stat()
                if (s.st_size,s.st_mtime_ns)==state:
                    matches.append(p)
            except Exception:
                continue
        self.previous=current
        if len(matches)>1:
            raise RuntimeError("certidão: mais de um novo PDF correspondente; nenhum arquivo copiado.")
        if not matches:
            return False
        # Exclusive creation prevents overwriting; preserve the original download.
        try:
            with self.destination.open("xb") as dst:
                try:
                    with matches[0].open("rb") as src:
                        shutil.copyfileobj(src,dst)
                except BaseException:
                    dst.close()
                    self.destination.unlink(missing_ok=True)
                    raise
        except FileExistsError:
            raise RuntimeError("certidão: destino já existe; não será sobrescrito.")
        return True
