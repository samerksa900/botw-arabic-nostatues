# -*- coding: utf-8 -*-
"""مثبت مود التعريب + حذف الأصنام لزيلدا BotW على Cemu (نسخة EU)."""
import os, re, sys, shutil, subprocess, datetime
import tkinter as tk
from tkinter import filedialog, messagebox

PACK = "BreathOfTheWild_Arabic_NoStatues"
ENTRY = f"graphicPacks/{PACK}/rules.txt"
CONFLICTS = ["BreathOfTheWild_NoStatues"]  # packs that replace the same files


def rtl(t):
    return "\n".join("‫" + l + "‬" for l in t.split("\n"))


TITLE = "مثبت مود التعريب وحذف الأصنام - زيلدا"


def payload_dir():
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "payload", PACK)


def default_cemu_dir():
    for d in (os.path.join(os.environ.get("APPDATA", ""), "Cemu"),):
        if os.path.isfile(os.path.join(d, "settings.xml")):
            return d
    return ""


def cemu_running():
    try:
        out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq Cemu.exe"], capture_output=True, text=True,
                             creationflags=0x08000000).stdout
        return "cemu.exe" in out.lower()
    except Exception:
        return False


def read_settings(d):
    p = os.path.join(d, "settings.xml")
    with open(p, encoding="utf-8") as f:
        return p, f.read()


def write_settings(p, text):
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    shutil.copy2(p, f"{p}.bak-{stamp}")
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def entry_re(name):
    return re.compile(r'[ \t]*<Entry filename="graphicPacks/' + re.escape(name) + r'/rules\.txt"\s*(/>|>.*?</Entry>)[ \t]*\r?\n?', re.S)


def set_enabled(text, enable):
    nl = "\r\n" if "\r\n" in text else "\n"
    names = [PACK] + (CONFLICTS if enable else [])
    for n in names:
        text = entry_re(n).sub("", text)
    if enable:
        line = f'        <Entry filename="{ENTRY}"/>{nl}'
        if "<GraphicPack>" in text:
            text = text.replace("<GraphicPack>" + nl, "<GraphicPack>" + nl + line, 1) if ("<GraphicPack>" + nl) in text \
                else text.replace("<GraphicPack>", "<GraphicPack>" + nl + line, 1)
        elif "<GraphicPack/>" in text:
            text = text.replace("<GraphicPack/>", f"<GraphicPack>{nl}{line}    </GraphicPack>", 1)
        else:
            text = text.replace("</content>", f"    <GraphicPack>{nl}{line}    </GraphicPack>{nl}</content>", 1)
    return text


def is_installed(d):
    if not d:
        return False, False
    files = os.path.isfile(os.path.join(d, "graphicPacks", PACK, "rules.txt"))
    try:
        _, t = read_settings(d)
        on = bool(entry_re(PACK).search(t))
    except Exception:
        on = False
    return files, on


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(TITLE)
        self.resizable(False, False)
        self.configure(bg="#1e2430", padx=24, pady=20)
        f, fb, fs = ("Segoe UI", 12), ("Segoe UI", 16, "bold"), ("Segoe UI", 10)
        fg, mute = "#f2f4f8", "#a8b3c7"
        self.dir = tk.StringVar(value=default_cemu_dir())

        tk.Label(self, text="زيلدا: نفس البرية — تعريب + حذف الأصنام", font=fb, bg="#1e2430", fg=fg).pack(anchor="e")
        tk.Label(self, text=rtl("يثبت تعريب هشام، ويحذف التماثيل والجنيات الكبيرة وذكرى التمثال، ويغير الكلمات الدينية.\nللنسخة الأوروبية (EU) من اللعبة على محاكي Cemu."),
                 font=fs, bg="#1e2430", fg=mute, justify="right").pack(anchor="e", pady=(4, 14))

        row = tk.Frame(self, bg="#1e2430"); row.pack(fill="x")
        tk.Button(row, text="تغيير", font=fs, command=self.pick, relief="flat", bg="#3a4456", fg=fg,
                  activebackground="#4a5670", padx=10).pack(side="left")
        tk.Entry(row, textvariable=self.dir, font=fs, width=44, justify="left", relief="flat",
                 bg="#2a3240", fg=fg, insertbackground=fg).pack(side="left", padx=8, ipady=4)
        tk.Label(row, text=rtl("مجلد إعدادات Cemu:"), font=fs, bg="#1e2430", fg=mute).pack(side="left")

        self.status = tk.Label(self, text="", font=f, bg="#1e2430", fg=fg, justify="right")
        self.status.pack(anchor="e", pady=14)

        btns = tk.Frame(self, bg="#1e2430"); btns.pack(fill="x")
        tk.Button(btns, text="تثبيت", font=fb, width=10, command=self.install, relief="flat", bg="#2f9e6a", fg="white",
                  activebackground="#38b97c").pack(side="right")
        tk.Button(btns, text="إزالة", font=f, width=8, command=self.uninstall, relief="flat", bg="#a8423f", fg="white",
                  activebackground="#c24d49").pack(side="right", padx=10)
        tk.Button(btns, text="فتح المجلد", font=f, command=self.open_dir, relief="flat", bg="#3a4456", fg=fg,
                  activebackground="#4a5670").pack(side="left")
        self.refresh()

    def cdir(self):
        return self.dir.get().strip().strip('"')

    def pick(self):
        d = filedialog.askdirectory(title="اختر المجلد الذي فيه settings.xml الخاص بـ Cemu")
        if d:
            self.dir.set(os.path.normpath(d)); self.refresh()

    def refresh(self):
        d = self.cdir()
        if not d or not os.path.isfile(os.path.join(d, "settings.xml")):
            self.status.config(text=rtl("⚠ لم أجد settings.xml — اضغط «تغيير» واختر مجلد إعدادات Cemu"), fg="#f0b85a"); return
        files, on = is_installed(d)
        if files and on:
            self.status.config(text=rtl("✔ المود مثبت ومفعل"), fg="#6fdc9c")
        elif files:
            self.status.config(text=rtl("المود موجود لكنه غير مفعل — اضغط «تثبيت»"), fg="#f0b85a")
        else:
            self.status.config(text="المود غير مثبت", fg="#a8b3c7")

    def check(self):
        d = self.cdir()
        if not os.path.isfile(os.path.join(d, "settings.xml")):
            messagebox.showerror(TITLE, "لم أجد ملف settings.xml في هذا المجلد."); return None
        if cemu_running():
            messagebox.showwarning(TITLE, "أغلق محاكي Cemu أولا ثم حاول مرة ثانية."); return None
        return d

    def install(self):
        d = self.check()
        if not d:
            return
        try:
            dst = os.path.join(d, "graphicPacks", PACK)
            if os.path.isdir(dst):
                shutil.rmtree(dst)
            shutil.copytree(payload_dir(), dst)
            p, t = read_settings(d)
            write_settings(p, set_enabled(t, True))
        except Exception as e:
            messagebox.showerror(TITLE, f"صار خطأ أثناء التثبيت:\n{e}"); return
        self.refresh()
        messagebox.showinfo(TITLE, "تم التثبيت ✔\n\nشغل Cemu ثم اللعبة.\nحزمة «No Statues» القديمة أُطفئت لأن هذه الحزمة تشملها.")

    def uninstall(self):
        d = self.check()
        if not d:
            return
        if not messagebox.askyesno(TITLE, "إزالة المود من Cemu؟"):
            return
        try:
            p, t = read_settings(d)
            write_settings(p, set_enabled(t, False))
            dst = os.path.join(d, "graphicPacks", PACK)
            if os.path.isdir(dst):
                shutil.rmtree(dst)
        except Exception as e:
            messagebox.showerror(TITLE, f"صار خطأ أثناء الإزالة:\n{e}"); return
        self.refresh()
        messagebox.showinfo(TITLE, "تمت الإزالة.")

    def open_dir(self):
        d = os.path.join(self.cdir(), "graphicPacks")
        if os.path.isdir(d):
            os.startfile(d)


if __name__ == "__main__":
    app = App()
    if "--screenshot" in sys.argv:  # used only to check the layout
        from PIL import ImageGrab
        def snap():
            app.update(); x, y = app.winfo_rootx(), app.winfo_rooty()
            ImageGrab.grab((x, y, x + app.winfo_width(), y + app.winfo_height())).save(sys.argv[-1]); app.destroy()
        app.after(800, snap)
    app.mainloop()
