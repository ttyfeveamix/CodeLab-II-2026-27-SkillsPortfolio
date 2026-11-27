from tkinter import *
from tkinter import messagebox
from PIL import ImageTk, Image
import os
import random

base_dir = os.path.dirname(os.path.abspath(__file__))
images_dir = os.path.join(base_dir, "resources", "images")

BASE_W = 1280
BASE_H = 720

root = Tk()
root.title("Alexa, Tell Me a Joke")
root.geometry(f"{BASE_W}x{BASE_H}")
root.config(bg="#2b0408")

icon_file = os.path.join(images_dir, "alexa.png")
if os.path.exists(icon_file):
    icon_open = Image.open(icon_file)
    icon_img = ImageTk.PhotoImage(icon_open)
    root.iconphoto(False, icon_img)

app_frame = Frame(root, width=BASE_W, height=BASE_H, bg="#2b0408", bd=0, highlightthickness=0)
app_frame.place(x=0, y=0)

bg_open = Image.open(os.path.join(images_dir, "alexa_background_1080p_clean.png"))
bg_resized = bg_open.resize((BASE_W, BASE_H))
bg_img = ImageTk.PhotoImage(bg_resized)

bg_label = Label(app_frame, image=bg_img, bd=0, highlightthickness=0)
bg_label.place(x=0, y=0)

jokes = []
seen = set()
last_idx = -1
current_setup = ""
current_punchline = ""
jokes_told = 0
can_rate = False
has_rated = False
rating_total = 0
rating_count = 0
timer_id = None
typing_lbl = None
typing_full = ""
slices = []


def get_slice(x, y, w, h):
    box = (max(0, x), max(0, y), max(1, x + w), max(1, y + h))
    part = bg_resized.crop(box)
    if part.size != (w, h) and w > 0 and h > 0:
        part = part.resize((w, h))
    img = ImageTk.PhotoImage(part)
    slices.append(img)
    return img


def load_jokes():
    global seen
    jokes.clear()
    seen.clear()
    path = os.path.join(base_dir, "resources", "randomJokes.txt")
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f.readlines():
                line = line.strip()
                if "?" in line:
                    parts = line.split("?", 1)
                    setup = parts[0].strip() + "?"
                    punch = parts[1].strip()
                    if punch:
                        jokes.append((setup, punch))
    except FileNotFoundError:
        messagebox.showerror("Error", "randomJokes.txt not found in resources folder!")


def next_joke_index():
    global seen
    if len(seen) >= len(jokes):
        seen.clear()
        if len(jokes) > 1 and last_idx != -1:
            seen.add(last_idx)

    pool = [i for i in range(len(jokes)) if i not in seen]
    pick = random.choice(pool)
    seen.add(pick)
    return pick


def finish_typing():
    global timer_id, typing_lbl, typing_full
    if timer_id is not None:
        root.after_cancel(timer_id)
        timer_id = None
    if typing_lbl is not None:
        typing_lbl.config(text=typing_full)
        typing_lbl = None
        typing_full = ""


def step_type(lbl, txt, idx, spd):
    global timer_id, typing_lbl, typing_full
    if idx <= len(txt):
        lbl.config(text=txt[:idx])
        timer_id = root.after(spd, lambda: step_type(lbl, txt, idx + 1, spd))
    else:
        timer_id = None
        typing_lbl = None
        typing_full = ""


def start_type(lbl, txt, fg, spd=20):
    global typing_lbl, typing_full
    finish_typing()
    typing_lbl = lbl
    typing_full = txt
    lbl.config(text="", fg=fg)
    step_type(lbl, txt, 0, spd)


def format_rating(prefix):
    if rating_count == 0:
        return prefix
    avg = rating_total / rating_count
    return f"{prefix}   Avg: {avg:.1f} ({rating_count})"


def reset_stars():
    for btn in stars:
        btn.config(text="☆", fg="#9c8254", state=DISABLED, cursor="arrow")
    rating_label.config(text=format_rating("Not rated yet"))


def toggle_punch_btn(active):
    if active:
        punchline_btn.config(state=NORMAL, cursor="hand2", bg="#d4ad64", fg="#260507")
    else:
        punchline_btn.config(state=DISABLED, cursor="arrow", bg="#8c7244", fg="#3b2c14")


def new_joke():
    global last_idx, current_setup, current_punchline, jokes_told, can_rate, has_rated
    if len(jokes) == 0:
        messagebox.showwarning("Warning", "No jokes available.")
        return

    finish_typing()

    idx = next_joke_index()
    last_idx = idx
    setup, punch = jokes[idx]
    current_setup = setup
    current_punchline = punch
    can_rate = False
    has_rated = False

    toggle_punch_btn(True)
    punchline_label.config(text="Your punchline will appear here...", fg="#d8c39e")
    start_type(setup_label, setup, "#fff7e6", 20)

    jokes_told += 1
    counter_label.config(text=f"Jokes told: {jokes_told}")
    reset_stars()


def show_punchline():
    global can_rate
    if current_punchline == "":
        return

    finish_typing()
    if current_setup != "":
        setup_label.config(text=current_setup, fg="#fff7e6")

    start_type(punchline_label, current_punchline, "#fff7e6", 20)
    can_rate = True
    toggle_punch_btn(False)

    if not has_rated:
        for btn in stars:
            btn.config(fg="#e5be6a", state=NORMAL, cursor="hand2")
        rating_label.config(text=format_rating("Not rated yet"))


def give_rating(score):
    global rating_total, rating_count, has_rated
    if not can_rate or has_rated:
        return

    for i in range(5):
        if i < score:
            stars[i].config(text="★", fg="#ffd166")
        else:
            stars[i].config(text="☆", fg="#e5be6a")

    for btn in stars:
        btn.config(state=DISABLED, cursor="arrow")

    has_rated = True
    rating_total += score
    rating_count += 1
    rating_label.config(text=format_rating(f"Rated {score}/5"))


def draw_ui(w, h):
    global bg_resized, bg_img
    w = max(1, w)
    h = max(1, h)
    slices.clear()

    app_frame.config(width=w, height=h)
    app_frame.place(x=0, y=0)

    bg_resized = bg_open.resize((w, h))
    bg_img = ImageTk.PhotoImage(bg_resized)
    bg_label.config(image=bg_img)
    bg_label.place(x=0, y=0, width=w, height=h)

    sx = w / BASE_W
    sy = h / BASE_H
    s = min(sx, sy)

    def place_lbl(lbl, x, y, bw, bh, f_size, style=None, anch=CENTER, wrap=None, pad_x=0):
        px, py = int(round(x * sx)), int(round(y * sy))
        pw, ph = max(1, int(round(bw * sx))), max(1, int(round(bh * sy)))
        sz = max(8, int(round(f_size * s)))
        fnt = ("Georgia", sz, style) if style else ("Georgia", sz)
        img = get_slice(px, py, pw, ph)
        lbl.config(image=img, compound="center", font=fnt, anchor=anch, padx=pad_x, pady=0, bd=0, highlightthickness=0)
        if wrap is not None:
            lbl.config(wraplength=max(1, int(round(wrap * sx))))
        lbl.place(x=px, y=py, width=pw, height=ph)

    def place_btn(btn, x, y, bw, bh, f_name, f_size, style=None):
        px, py = int(round(x * sx)), int(round(y * sy))
        pw, ph = max(1, int(round(bw * sx))), max(1, int(round(bh * sy)))
        sz = max(8, int(round(f_size * s)))
        fnt = (f_name, sz, style) if style else (f_name, sz)
        btn.config(font=fnt, bd=0, highlightthickness=0)
        btn.place(x=px, y=py, width=pw, height=ph)

    place_lbl(title_label, 0, 103, 1280, 54, 30, "bold", CENTER)
    place_lbl(counter_label, 865, 192, 190, 26, 10, "bold", CENTER)
    place_lbl(setup_label, 445, 232, 665, 130, 20, "bold", CENTER, 625)
    place_lbl(punchline_label, 445, 388, 665, 80, 14, "italic", CENTER, 625)
    place_lbl(rate_title, 440, 483, 660, 28, 13, "bold", CENTER)
    place_lbl(rating_label, 440, 582, 660, 24, 11, "italic", CENTER)
    place_lbl(shortcuts_label, 0, 611, 1280, 24, 10, None, CENTER)

    place_btn(joke_btn, 175, 188, 205, 48, "Georgia", 10, "bold")
    place_btn(punchline_btn, 175, 248, 205, 48, "Georgia", 10, "bold")
    place_btn(next_btn, 175, 308, 205, 48, "Georgia", 10, "bold")
    place_btn(fullscreen_btn, 175, 434, 205, 46, "Georgia", 10, "bold")
    place_btn(quit_btn, 175, 492, 205, 46, "Georgia", 10, "bold")

    for i in range(5):
        place_btn(stars[i], 570 + (i * 83), 516, 70, 56, "Arial", 16)


def toggle_fullscreen():
    fs = not root.attributes("-fullscreen")
    root.attributes("-fullscreen", fs)
    root.update_idletasks()
    if fs:
        fullscreen_btn.config(text="Windowed")
        draw_ui(root.winfo_screenwidth(), root.winfo_screenheight())
    else:
        fullscreen_btn.config(text="Full Screen")
        draw_ui(BASE_W, BASE_H)


def exit_fullscreen(event):
    if root.attributes("-fullscreen"):
        toggle_fullscreen()


def quit_app():
    if messagebox.askyesno("Quit", "Are you sure you want to quit?"):
        root.destroy()


def key_pressed(event):
    k = event.keysym.lower()
    if k == "return":
        new_joke()
    elif k == "p" and current_punchline != "":
        show_punchline()
    elif k == "n":
        new_joke()
    elif k in ["1", "2", "3", "4", "5"]:
        give_rating(int(k))
    elif k == "f11":
        toggle_fullscreen()
    elif k == "q":
        quit_app()


title_label = Label(app_frame, text="Alexa, Tell Me a Joke", fg="#f5d58a")
counter_label = Label(app_frame, text="Jokes told: 0", fg="#e5be6a")
setup_label = Label(app_frame, text="Press the button and I will tell you a joke!", fg="#fff7e6", justify=CENTER)
punchline_label = Label(app_frame, text="Your punchline will appear here...", fg="#d8c39e", justify=CENTER)
rate_title = Label(app_frame, text="Rate this joke", fg="#f5e6c4")
rating_label = Label(app_frame, text="Not rated yet", fg="#d8c39e")
shortcuts_label = Label(app_frame, text="Enter = joke  •  P = punchline  •  N = next  •  1–5 = rate  •  F11 = full screen  •  Q = quit", fg="#e5be6a")

joke_btn = Button(app_frame, text="Alexa, Tell Me a Joke", bg="#d4ad64", fg="#260507", activebackground="#e0be7b", activeforeground="#260507", command=new_joke)
punchline_btn = Button(app_frame, text="Show Punchline", bg="#8c7244", fg="#3b2c14", disabledforeground="#3b2c14", activebackground="#e0be7b", activeforeground="#260507", state=DISABLED, command=show_punchline)
next_btn = Button(app_frame, text="Next Joke", bg="#d4ad64", fg="#260507", activebackground="#e0be7b", activeforeground="#260507", command=new_joke)
fullscreen_btn = Button(app_frame, text="Full Screen", bg="#4a090e", fg="#f5e6c4", activebackground="#5e0d14", activeforeground="#ffffff", command=toggle_fullscreen)
quit_btn = Button(app_frame, text="Quit", bg="#8c1d24", fg="#fff5e4", activebackground="#a6242c", activeforeground="#ffffff", command=quit_app)

stars = []
for i in range(5):
    s_btn = Button(
        app_frame,
        text="☆",
        bg="#3b070c",
        fg="#9c8254",
        disabledforeground="#9c8254",
        activebackground="#520b12",
        activeforeground="#ffd166",
        state=DISABLED,
        command=lambda val=i + 1: give_rating(val)
    )
    stars.append(s_btn)

draw_ui(BASE_W, BASE_H)

root.bind("<Key>", key_pressed)
root.bind("<Escape>", exit_fullscreen)

load_jokes()
root.mainloop()