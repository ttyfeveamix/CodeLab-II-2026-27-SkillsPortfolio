from tkinter import *
from tkinter import messagebox
from PIL import ImageTk, Image
import os
import random

# resolve resource directories relative to this script
base_dir = os.path.dirname(os.path.abspath(__file__))
img_dir = os.path.join(base_dir, "resources", "images")

# main window setup
root = Tk()
root.title("Alexa, Tell Me a Joke")
root.geometry("1280x720")
root.minsize(640, 360)
root.config(bg="#2b0408")

# load window icon if available
icon_path = os.path.join(img_dir, "jokes-transparent-stamp-red-grunge-png-rubber-seal-408533477.webp")
if os.path.exists(icon_path):
    try:
        icon_img = ImageTk.PhotoImage(Image.open(icon_path))
        root.iconphoto(False, icon_img)
    except Exception:
        pass

# load raw background image for dynamic scaling
bg_raw = None
bg_path = os.path.join(img_dir, "alexa_background_1080p_clean.png")
if os.path.exists(bg_path):
    try:
        bg_raw = Image.open(bg_path)
    except Exception:
        bg_raw = None

# joke and rating state
jokes = []
last_joke = -1
punchline = ""
total_jokes = 0
can_rate = False
rated = False
rating_sum = 0
rating_count = 0

bg_photo = None
label_photos = []


# load question/answer jokes from randomJokes.txt
def load_jokes():
    file_path = os.path.join(base_dir, "resources", "randomJokes.txt")
    if not os.path.exists(file_path):
        messagebox.showerror("Error", "randomJokes.txt not found")
        return

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if "?" in line:
                    q, a = line.split("?", 1)
                    if q.strip() and a.strip():
                        jokes.append((q.strip() + "?", a.strip()))
    except Exception as err:
        messagebox.showerror("Error", f"Could not read randomJokes.txt:\n{err}")


# append average rating summary when ratings exist
def get_avg_text(msg):
    if rating_count == 0:
        return msg
    avg = rating_sum / rating_count
    return f"{msg}   Avg: {avg:.1f} ({rating_count})"


# lock and clear star buttons between jokes
def reset_stars():
    for b in stars:
        b.config(text="☆", fg="#9c8254", state=DISABLED)
    rating_label.config(text=get_avg_text("Not rated yet"))


# pick a random joke without repeating the previous one
def tell_joke():
    global last_joke, punchline, total_jokes, can_rate, rated
    if not jokes:
        messagebox.showwarning("Warning", "No jokes found")
        return

    idx = random.randint(0, len(jokes) - 1)
    while len(jokes) > 1 and idx == last_joke:
        idx = random.randint(0, len(jokes) - 1)

    last_joke = idx
    setup, punchline = jokes[idx]
    can_rate = False
    rated = False

    setup_label.config(text=setup, fg="#fff7e6")
    punch_label.config(text="Your punchline will appear here...", fg="#d8c39e")
    punch_btn.config(state=NORMAL, bg="#d4ad64", fg="#260507")

    total_jokes += 1
    count_label.config(text=f"Jokes told: {total_jokes}")
    reset_stars()


# reveal punchline and enable star rating for the current joke
def show_punchline():
    global can_rate
    if not punchline:
        return
    punch_label.config(text=punchline, fg="#fff7e6")
    punch_btn.config(state=DISABLED, bg="#8c7244", fg="#3b2c14")
    can_rate = True

    if not rated:
        for b in stars:
            b.config(fg="#e5be6a", state=NORMAL)
        rating_label.config(text=get_avg_text("Not rated yet"))


# record a 1-5 rating once per joke and update average
def rate_joke(score):
    global rating_sum, rating_count, rated
    if not can_rate or rated:
        return

    for i in range(5):
        if i < score:
            stars[i].config(text="★", fg="#ffd166")
        else:
            stars[i].config(text="☆", fg="#e5be6a")

    for b in stars:
        b.config(state=DISABLED)

    rated = True
    rating_sum += score
    rating_count += 1
    rating_label.config(text=get_avg_text(f"Rated {score}/5"))


# crop matching background slice so label text sits seamlessly over bg
def apply_label_crop(lbl, bg_im, x, y, w, h, sx, sy):
    px, py = int(x * sx), int(y * sy)
    pw, ph = max(1, int(w * sx)), max(1, int(h * sy))
    if bg_im is not None:
        cropped = bg_im.crop((px, py, px + pw, py + ph))
        photo = ImageTk.PhotoImage(cropped)
        label_photos.append(photo)
        lbl.config(image=photo, compound="center")
    lbl.place(x=px, y=py, width=pw, height=ph)


# scale background, labels, buttons, and stars to window size
def layout_ui(w, h):
    global bg_photo, label_photos
    if w < 50 or h < 50:
        return

    sx = w / 1280
    sy = h / 720
    sf = min(sx, sy)

    bg_im = None
    if bg_raw is not None:
        bg_im = bg_raw.resize((w, h))
        bg_photo = ImageTk.PhotoImage(bg_im)
        bg_label.config(image=bg_photo)
    bg_label.place(x=0, y=0, width=w, height=h)

    label_photos = []

    apply_label_crop(title_label, bg_im, 0, 103, 1280, 54, sx, sy)
    title_label.config(font=("Georgia", max(8, int(30 * sf)), "bold"))

    apply_label_crop(count_label, bg_im, 865, 192, 190, 26, sx, sy)
    count_label.config(font=("Georgia", max(8, int(10 * sf)), "bold"))

    apply_label_crop(setup_label, bg_im, 445, 232, 665, 130, sx, sy)
    setup_label.config(font=("Georgia", max(8, int(20 * sf)), "bold"), wraplength=int(625 * sx))

    apply_label_crop(punch_label, bg_im, 445, 388, 665, 80, sx, sy)
    punch_label.config(font=("Georgia", max(8, int(14 * sf)), "italic"), wraplength=int(625 * sx))

    apply_label_crop(rate_title, bg_im, 440, 483, 660, 28, sx, sy)
    rate_title.config(font=("Georgia", max(8, int(13 * sf)), "bold"))

    apply_label_crop(rating_label, bg_im, 440, 582, 660, 24, sx, sy)
    rating_label.config(font=("Georgia", max(8, int(11 * sf)), "italic"))

    apply_label_crop(keys_label, bg_im, 0, 611, 1280, 24, sx, sy)
    keys_label.config(font=("Georgia", max(8, int(10 * sf))))

    # position main action buttons on the left panel
    b_font = ("Georgia", max(8, int(10 * sf)), "bold")
    for btn, bx, by, bw, bh in [
        (joke_btn, 175, 188, 205, 48),
        (punch_btn, 175, 248, 205, 48),
        (next_btn, 175, 308, 205, 48),
        (fs_btn, 175, 434, 205, 46),
        (quit_btn, 175, 492, 205, 46),
    ]:
        btn.config(font=b_font)
        btn.place(x=int(bx * sx), y=int(by * sy), width=int(bw * sx), height=int(bh * sy))

    # position 1-5 rating star buttons
    s_font = ("Arial", max(10, int(16 * sf)))
    for i in range(5):
        stars[i].config(font=s_font)
        stars[i].place(
            x=int((570 + i * 83) * sx),
            y=int(516 * sy),
            width=int(70 * sx),
            height=int(56 * sy),
        )


# relayout when the main window is resized
def on_resize(event):
    if event.widget is not root:
        return
    layout_ui(event.width, event.height)


# toggle fullscreen mode and update button label
def toggle_fullscreen():
    state = not root.attributes("-fullscreen")
    root.attributes("-fullscreen", state)
    fs_btn.config(text="Windowed" if state else "Full Screen")
    root.update_idletasks()
    layout_ui(root.winfo_width(), root.winfo_height())


# exit fullscreen when Escape is pressed
def close_fullscreen(event):
    if root.attributes("-fullscreen"):
        root.attributes("-fullscreen", False)
        fs_btn.config(text="Full Screen")
        root.update_idletasks()
        layout_ui(root.winfo_width(), root.winfo_height())


# ask confirmation before closing the app
def quit_program():
    if messagebox.askyesno("Quit", "Are you sure you want to quit?"):
        root.destroy()


# keyboard shortcuts for jokes, punchline, rating, fullscreen and quit
def key_event(event):
    k = event.keysym.lower()
    if k in ("return", "n"):
        tell_joke()
    elif k == "p":
        show_punchline()
    elif k in ("1", "2", "3", "4", "5"):
        rate_joke(int(k))
    elif k == "f11":
        toggle_fullscreen()
    elif k == "q":
        quit_program()


# background and display labels
bg_label = Label(root, bg="#2b0408", bd=0, highlightthickness=0)
bg_label.place(x=0, y=0, width=1280, height=720)

title_label = Label(root, text="Alexa, Tell Me a Joke", bg="#2b0408", fg="#f5d58a", bd=0, highlightthickness=0)
count_label = Label(root, text="Jokes told: 0", bg="#2b0408", fg="#e5be6a", bd=0, highlightthickness=0)
setup_label = Label(root, text="Press the button and I will tell you a joke!", bg="#2b0408", fg="#fff7e6", justify=CENTER, bd=0, highlightthickness=0)
punch_label = Label(root, text="Your punchline will appear here...", bg="#2b0408", fg="#d8c39e", justify=CENTER, bd=0, highlightthickness=0)
rate_title = Label(root, text="Rate this joke", bg="#2b0408", fg="#f5e6c4", bd=0, highlightthickness=0)
rating_label = Label(root, text="Not rated yet", bg="#2b0408", fg="#d8c39e", bd=0, highlightthickness=0)
keys_label = Label(root, text="Enter = joke  •  P = punchline  •  N = next  •  1–5 = rate  •  F11 = full screen  •  Q = quit", bg="#2b0408", fg="#e5be6a", bd=0, highlightthickness=0)

# action and rating buttons
joke_btn = Button(root, text="Alexa, Tell Me a Joke", bg="#d4ad64", fg="#260507", command=tell_joke)
punch_btn = Button(root, text="Show Punchline", bg="#8c7244", fg="#3b2c14", state=DISABLED, command=show_punchline)
next_btn = Button(root, text="Next Joke", bg="#d4ad64", fg="#260507", command=tell_joke)
fs_btn = Button(root, text="Full Screen", bg="#4a090e", fg="#f5e6c4", command=toggle_fullscreen)
quit_btn = Button(root, text="Quit", bg="#8c1d24", fg="#fff5e4", command=quit_program)

stars = [
    Button(
        root,
        text="☆",
        bg="#3b070c",
        fg="#9c8254",
        state=DISABLED,
        command=lambda val=i + 1: rate_joke(val)
    )
    for i in range(5)
]

# bind window resize, shortcuts, and Escape
root.bind("<Configure>", on_resize)
root.bind("<Key>", key_event)
root.bind("<Escape>", close_fullscreen)

# load jokes, set initial layout, and start main loop
load_jokes()
if not jokes:
    joke_btn.config(state=DISABLED)
    next_btn.config(state=DISABLED)
    setup_label.config(text="No jokes available.")

layout_ui(1280, 720)
root.mainloop()