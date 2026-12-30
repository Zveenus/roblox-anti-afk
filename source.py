import ctypes
import random
import threading
import time
import tkinter as tk
from ctypes import wintypes

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

ULONG_PTR = ctypes.c_size_t

INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_SCANCODE = 0x0008
SW_MINIMIZE = 6
SW_RESTORE = 9

SCAN = {"W": 0x11, "A": 0x1E, "S": 0x1F, "D": 0x20, "SPACE": 0x39}

COMBOS = [
    ["A", "D"],
    ["W", "S"],
    ["A", "D", "SPACE"],
    ["W", "S", "SPACE"],
    ["A", "D", "W", "S"],
    ["A", "D", "W", "S", "SPACE"],
    ["SPACE"],
]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class INPUT(ctypes.Structure):
    class _U(ctypes.Union):
        _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT), ("hi", HARDWAREINPUT)]

    _anonymous_ = ("u",)
    _fields_ = [("type", wintypes.DWORD), ("u", _U)]


user32.SendInput.argtypes = (wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int)
user32.SendInput.restype = wintypes.UINT
user32.GetForegroundWindow.restype = wintypes.HWND
user32.SetForegroundWindow.argtypes = (wintypes.HWND,)
user32.IsIconic.argtypes = (wintypes.HWND,)
user32.IsWindow.argtypes = (wintypes.HWND,)
user32.IsWindowVisible.argtypes = (wintypes.HWND,)
user32.ShowWindow.argtypes = (wintypes.HWND, ctypes.c_int)
user32.BringWindowToTop.argtypes = (wintypes.HWND,)
user32.GetWindowThreadProcessId.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
user32.AttachThreadInput.argtypes = (wintypes.DWORD, wintypes.DWORD, wintypes.BOOL)
user32.GetClassNameW.argtypes = (wintypes.HWND, wintypes.LPWSTR, ctypes.c_int)
user32.GetWindowTextW.argtypes = (wintypes.HWND, wintypes.LPWSTR, ctypes.c_int)
user32.keybd_event.argtypes = (wintypes.BYTE, wintypes.BYTE, wintypes.DWORD, ULONG_PTR)

ENUM_PROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows.argtypes = (ENUM_PROC, wintypes.LPARAM)


def send_key(name, down):
    flags = KEYEVENTF_SCANCODE | (0 if down else KEYEVENTF_KEYUP)
    inp = INPUT(type=INPUT_KEYBOARD)
    inp.ki = KEYBDINPUT(0, SCAN[name], flags, 0, 0)
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))


def find_roblox():
    found = []

    def cb(hwnd, _):
        if not user32.IsWindowVisible(hwnd) and not user32.IsIconic(hwnd):
            return True
        cls = ctypes.create_unicode_buffer(256)
        title = ctypes.create_unicode_buffer(256)
        user32.GetClassNameW(hwnd, cls, 256)
        user32.GetWindowTextW(hwnd, title, 256)
        if cls.value == "WINDOWSCLIENT" or title.value == "Roblox":
            found.append(hwnd)
        return True

    user32.EnumWindows(ENUM_PROC(cb), 0)
    return found[0] if found else None


def focus(hwnd):
    if user32.IsIconic(hwnd):
        user32.ShowWindow(hwnd, SW_RESTORE)
        time.sleep(0.3)
    fg = user32.GetForegroundWindow()
    cur = kernel32.GetCurrentThreadId()
    fg_thread = user32.GetWindowThreadProcessId(fg, None) if fg else 0
    attached = False
    if fg_thread and fg_thread != cur:
        attached = bool(user32.AttachThreadInput(cur, fg_thread, True))
    user32.keybd_event(0x12, 0, 0, 0)
    user32.keybd_event(0x12, 0, 2, 0)
    user32.BringWindowToTop(hwnd)
    user32.SetForegroundWindow(hwnd)
    if attached:
        user32.AttachThreadInput(cur, fg_thread, False)
    end = time.time() + 2.5
    while time.time() < end:
        if user32.GetForegroundWindow() == hwnd:
            return True
        time.sleep(0.05)
    return user32.GetForegroundWindow() == hwnd


def perform_inputs():
    for _ in range(random.randint(3, 5)):
        combo = random.choice(COMBOS)
        keys = combo[:]
        random.shuffle(keys)
        for k in keys:
            send_key(k, True)
            time.sleep(random.uniform(0.01, 0.05))
        time.sleep(random.uniform(0.15, 0.6))
        random.shuffle(keys)
        for k in keys:
            send_key(k, False)
            time.sleep(random.uniform(0.01, 0.05))
        time.sleep(random.uniform(0.2, 0.7))


def run_cycle():
    rb = find_roblox()
    if not rb:
        return False
    prev = user32.GetForegroundWindow()
    was_min = bool(user32.IsIconic(rb))
    ok = focus(rb)
    if ok:
        time.sleep(0.5)
        perform_inputs()
    if was_min:
        user32.ShowWindow(rb, SW_MINIMIZE)
    if prev and prev != rb and user32.IsWindow(prev):
        focus(prev)
    return ok


BG = "#0f1117"
CARD = "#181b24"
CARD_EDGE = "#262a36"
TEXT = "#e8eaf0"
MUTED = "#7d8394"
GREEN = "#3ddc84"
GREEN_H = "#5ee89b"
RED = "#ff5c6c"
RED_H = "#ff7d8a"
BLUE = "#5b8cff"
BTN = "#252a38"
BTN_H = "#303648"
FONT = "Segoe UI"


def make_button(parent, text, cmd, bg, hover, fg, font=(FONT, 10, "bold"), padx=14, pady=8):
    b = tk.Label(parent, text=text, bg=bg, fg=fg, font=font, cursor="hand2", padx=padx, pady=pady)
    b.normal = bg
    b.hover = hover
    b.bind("<Enter>", lambda e: b.config(bg=b.hover))
    b.bind("<Leave>", lambda e: b.config(bg=b.normal))
    b.bind("<Button-1>", lambda e: cmd())
    return b


class App:
    def __init__(self, root):
        self.root = root
        root.title("Roblox Anti-AFK")
        root.configure(bg=BG)
        root.resizable(False, False)
        self.running = False
        self.busy = False
        self.next_run = 0.0
        self.cycle_total = 1.0
        self.mins = 5.0

        wrap = tk.Frame(root, bg=BG)
        wrap.pack(padx=22, pady=20)

        tk.Label(wrap, text="Roblox Anti-AFK", bg=BG, fg=TEXT, font=(FONT, 17, "bold")).pack(anchor="w")
        tk.Label(wrap, text="Stay in game. Stay unkicked.", bg=BG, fg=MUTED, font=(FONT, 9)).pack(anchor="w", pady=(0, 14))

        card = tk.Frame(wrap, bg=CARD, highlightbackground=CARD_EDGE, highlightthickness=1)
        card.pack(fill="x")
        inner = tk.Frame(card, bg=CARD)
        inner.pack(fill="x", padx=18, pady=16)

        self.countdown = tk.Label(inner, text="--:--", bg=CARD, fg=TEXT, font=("Consolas", 38, "bold"))
        self.countdown.pack()

        row = tk.Frame(inner, bg=CARD)
        row.pack(pady=(0, 10))
        self.dot = tk.Canvas(row, width=10, height=10, bg=CARD, highlightthickness=0)
        self.dot_item = self.dot.create_oval(1, 1, 9, 9, fill=MUTED, outline="")
        self.dot.pack(side="left", padx=(0, 7))
        self.status = tk.Label(row, text="Stopped", bg=CARD, fg=MUTED, font=(FONT, 10))
        self.status.pack(side="left")

        self.bar = tk.Canvas(inner, width=260, height=6, bg=CARD_EDGE, highlightthickness=0)
        self.bar_item = self.bar.create_rectangle(0, 0, 0, 6, fill=BLUE, outline="")
        self.bar.pack(pady=(0, 16))

        irow = tk.Frame(inner, bg=CARD)
        irow.pack(fill="x")
        tk.Label(irow, text="Interval", bg=CARD, fg=MUTED, font=(FONT, 10)).pack(side="left")
        make_button(irow, "+", lambda: self.step(0.5), BTN, BTN_H, TEXT, padx=10, pady=2).pack(side="right")
        self.value = tk.Label(irow, text="5 min", bg=CARD, fg=TEXT, font=(FONT, 10, "bold"), width=8)
        self.value.pack(side="right", padx=4)
        make_button(irow, "\u2212", lambda: self.step(-0.5), BTN, BTN_H, TEXT, padx=10, pady=2).pack(side="right")

        self.jitter = tk.BooleanVar(value=True)
        tk.Checkbutton(
            inner, text="Randomize timing slightly", variable=self.jitter,
            bg=CARD, fg=TEXT, selectcolor=BTN, activebackground=CARD, activeforeground=TEXT,
            font=(FONT, 9), bd=0, highlightthickness=0, cursor="hand2",
        ).pack(anchor="w", pady=(12, 0))

        btns = tk.Frame(wrap, bg=BG)
        btns.pack(fill="x", pady=(14, 0))
        btns.columnconfigure(0, weight=3)
        btns.columnconfigure(1, weight=2)
        self.toggle = make_button(btns, "Start", self.toggle_run, GREEN, GREEN_H, "#08130d", font=(FONT, 11, "bold"), pady=10)
        self.toggle.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        make_button(btns, "Test now", self.test, BTN, BTN_H, TEXT, font=(FONT, 10, "bold"), pady=10).grid(row=0, column=1, sticky="ew")

        self.info = tk.Label(wrap, text="No runs yet", bg=BG, fg=MUTED, font=(FONT, 9))
        self.info.pack(anchor="w", pady=(12, 0))

        root.update_idletasks()
        try:
            hwnd = user32.GetParent(root.winfo_id())
            val = ctypes.c_int(1)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(val), ctypes.sizeof(val))
        except Exception:
            pass

        self.tick()

    def set_status(self, text, color):
        self.status.config(text=text, fg=color)
        self.dot.itemconfig(self.dot_item, fill=color)

    def set_bar(self, frac):
        frac = max(0.0, min(1.0, frac))
        self.bar.coords(self.bar_item, 0, 0, int(260 * frac), 6)

    def step(self, delta):
        self.mins = max(0.5, min(15.0, self.mins + delta))
        self.value.config(text=f"{self.mins:g} min")

    def interval(self):
        base = self.mins * 60
        if self.jitter.get():
            base = max(20.0, base + random.uniform(-15, 15))
        return base

    def schedule(self):
        self.cycle_total = self.interval()
        self.next_run = time.time() + self.cycle_total

    def toggle_run(self):
        if self.running:
            self.running = False
            self.toggle.config(text="Start", bg=GREEN, fg="#08130d")
            self.toggle.normal, self.toggle.hover = GREEN, GREEN_H
            self.countdown.config(text="--:--", fg=TEXT)
            self.set_status("Stopped", MUTED)
            self.set_bar(0)
        else:
            self.running = True
            self.toggle.config(text="Stop", bg=RED, fg="#ffffff")
            self.toggle.normal, self.toggle.hover = RED, RED_H
            self.schedule()

    def test(self):
        self.fire(reschedule=False)

    def fire(self, reschedule=True):
        if self.busy:
            return
        self.busy = True
        self.countdown.config(text="GO", fg=BLUE)
        self.set_status("Sending inputs", BLUE)
        self.set_bar(1)

        def work():
            ok = run_cycle()
            self.root.after(0, lambda: self.done(ok, reschedule))

        threading.Thread(target=work, daemon=True).start()

    def done(self, ok, reschedule):
        self.busy = False
        stamp = time.strftime("%H:%M:%S")
        self.info.config(text=f"Last run {stamp}  \u2022  {'sent' if ok else 'Roblox not found'}", fg=MUTED if ok else RED)
        self.countdown.config(fg=TEXT)
        if reschedule and self.running:
            self.schedule()
        elif not self.running:
            self.countdown.config(text="--:--")
            self.set_status("Stopped", MUTED)
            self.set_bar(0)

    def tick(self):
        if self.running and not self.busy:
            left = max(0.0, self.next_run - time.time())
            if left <= 0:
                self.fire()
            else:
                s = int(left)
                self.countdown.config(text=f"{s // 60:02d}:{s % 60:02d}")
                self.set_status("Running", GREEN)
                self.set_bar(1 - left / self.cycle_total)
        self.root.after(250, self.tick)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()