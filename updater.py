"""GitHub Releases থেকে নতুন .exe নামিয়ে app নিজেকে update করে।"""
import os
import subprocess
import sys
import time
import tkinter as tk
from tkinter import messagebox
import urllib.error
import urllib.request

from version import VERSION

REPO = "mahinrahaman223344-ai/uths-marksheet-builder"
# GitHub API-তে ঘণ্টায় সীমিত request, তাই সাধারণ release link ব্যবহার করা হয়
BASE = f"https://github.com/{REPO}/releases"
EXE_NAME = "UTHS_Marksheet_Builder.exe"


def _number(tag):
    return tuple(int(x) for x in tag.lstrip("v").split("."))


def _open(url, timeout):
    req = urllib.request.Request(url, headers={"User-Agent": "uths-updater"})
    return urllib.request.urlopen(req, timeout=timeout)


def _remove_old(old):
    # update-এর ঠিক পরে পুরোনো app বন্ধ হতে একটু সময় লাগে, তাই কয়েকবার চেষ্টা
    for _ in range(20):
        try:
            os.remove(old)
            return
        except FileNotFoundError:
            return
        except OSError:
            time.sleep(0.5)


def check_for_update():
    if not getattr(sys, "frozen", False):  # PyCharm থেকে চালালে কিছু করবে না
        return
    exe = sys.executable
    new, old = exe + ".new", exe + ".old"
    window = None
    _remove_old(old)
    log = os.path.join(os.path.dirname(exe), "update_log.txt")
    try:
        os.remove(log)  # আগের version-এর রেখে যাওয়া file
    except OSError:
        pass
    try:
        with _open(BASE + "/latest", 5) as r:
            tag = r.geturl().rsplit("/", 1)[-1]  # যেমন v1.0.4
        if _number(tag) <= _number(VERSION):
            return

        window = tk.Tk()
        window.title("Update")
        tk.Label(window, text="নতুন version নামছে, একটু অপেক্ষা করুন...",
                 padx=30, pady=25).pack()
        window.update()

        size = 0
        url = f"{BASE}/download/{tag}/{EXE_NAME}"
        with _open(url, 30) as r, open(new, "wb") as f:
            total = int(r.headers["Content-Length"])
            while chunk := r.read(262144):
                f.write(chunk)
                size += len(chunk)
                window.update()
        if size != total:
            raise ValueError("download অসম্পূর্ণ")

        os.replace(exe, old)
        try:
            os.replace(new, exe)
        except OSError:
            os.replace(old, exe)
            raise
        env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")
        subprocess.Popen([exe], env=env)
    except Exception as e:
        # সমস্যা হলে কারণ দেখাবে, তারপর পুরোনো app-ই চলবে
        if window is not None:
            window.destroy()
        offline = (isinstance(e, urllib.error.URLError)
                   and not isinstance(e, urllib.error.HTTPError))
        if offline:  # internet না থাকলে চুপচাপ পুরোনো app চলবে
            return
        root = tk.Tk()
        root.withdraw()
        messagebox.showwarning("Update হয়নি", f"Version {VERSION}\n{e!r}")
        root.destroy()
        return
    sys.exit(0)
