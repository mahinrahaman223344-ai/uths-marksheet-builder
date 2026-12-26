"""GitHub Releases থেকে নতুন .exe নামিয়ে app নিজেকে update করে।"""
import hashlib
import json
import os
import subprocess
import sys
import tkinter as tk
import urllib.request

from version import VERSION

REPO = "mahinrahaman223344-ai/uths-marksheet-builder"
API = f"https://api.github.com/repos/{REPO}/releases/latest"


def _number(tag):
    return tuple(int(x) for x in tag.lstrip("v").split("."))


def _open(url, timeout):
    req = urllib.request.Request(url, headers={"User-Agent": "uths-updater"})
    return urllib.request.urlopen(req, timeout=timeout)


def check_for_update():
    if not getattr(sys, "frozen", False):  # PyCharm থেকে চালালে কিছু করবে না
        return
    exe = sys.executable
    new, old = exe + ".new", exe + ".old"
    window = None
    try:
        if os.path.exists(old):
            os.remove(old)
    except OSError:
        pass
    try:
        with _open(API, 5) as r:
            release = json.load(r)
        if _number(release["tag_name"]) <= _number(VERSION):
            return
        asset = next(a for a in release["assets"] if a["name"].endswith(".exe"))

        window = tk.Tk()
        window.title("Update")
        tk.Label(window, text="নতুন version নামছে, একটু অপেক্ষা করুন...",
                 padx=30, pady=25).pack()
        window.update()

        digest = hashlib.sha256()
        size = 0
        with _open(asset["browser_download_url"], 30) as r, open(new, "wb") as f:
            while chunk := r.read(262144):
                f.write(chunk)
                digest.update(chunk)
                size += len(chunk)
                window.update()
        expected = asset.get("digest")
        if size != asset["size"] or (
                expected and expected != "sha256:" + digest.hexdigest()):
            raise ValueError("download অসম্পূর্ণ")

        os.replace(exe, old)
        try:
            os.replace(new, exe)
        except OSError:
            os.replace(old, exe)
            raise
        env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")
        subprocess.Popen([exe], env=env)
    except Exception:
        # internet না থাকলে বা সমস্যা হলে পুরোনো app-ই চলবে
        if window is not None:
            window.destroy()
        return
    sys.exit(0)
