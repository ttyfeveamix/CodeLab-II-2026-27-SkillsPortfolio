from tkinter import *
from PIL import ImageTk, Image
import json
import os
import random

# set up pygame audio if available so missing sound files still let the quiz run
try:
    import pygame
    pygame.mixer.init()
    audio_ok = True
except Exception:
    audio_ok = False

# main window setup for the quiz app
root = Tk()
root.title("Maths Quiz")
root.geometry("900x550")
root.minsize(640, 360)
# allow window resizing with mouse and native title-bar controls
root.resizable(True, True)

# colour palette
CREAM = "#F2D9D4"
DARK = "#2E0000"
BUTTON = "#4A0A0A"
SELECTED_BG = "#8B3939"
RED_BTN = "#9E1B1B"

# resolve base directory so resource paths work regardless of run location
base_dir = os.path.dirname(os.path.abspath(__file__))
img_dir = os.path.join(base_dir, "Resources", "Images")
snd_dir = os.path.join(base_dir, "Resources", "Audio")
best_file = os.path.join(base_dir, "best_score.json")

# load raw background images so they can resize cleanly with the window
title_raw = Image.open(os.path.join(img_dir, "title.png"))
diff_raw = Image.open(os.path.join(img_dir, "difficulty.png"))
q_raw = Image.open(os.path.join(img_dir, "question.png"))
res_raw = Image.open(os.path.join(img_dir, "results.png"))
fs_raw = Image.open(os.path.join(img_dir, "fullscreen.png"))
logo_raw = Image.open(os.path.join(img_dir, "math_symbols_transparent.png")).resize((64, 64))

fs_icon = ImageTk.PhotoImage(fs_raw.resize((18, 18)))
win_logo = ImageTk.PhotoImage(logo_raw)
root.iconphoto(True, win_logo)

# load sound effects and looping background music if audio is active
correct_sfx = None
wrong_sfx = None
music_ok = False

if audio_ok:
    try:
        correct_sfx = pygame.mixer.Sound(os.path.join(snd_dir, "correct.wav"))
        correct_sfx.set_volume(0.7)
    except Exception:
        pass
    try:
        wrong_sfx = pygame.mixer.Sound(os.path.join(snd_dir, "wrong.wav"))
        wrong_sfx.set_volume(0.7)
    except Exception:
        pass
    try:
        pygame.mixer.music.load(os.path.join(snd_dir, "backgroundmusic.mp3"))
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
        music_ok = True
    except Exception:
        pass


# load saved high score safely, defaulting to 0 if missing
def load_best():
    try:
        with open(best_file, "r") as f:
            return json.load(f).get("best_score", 0)
    except Exception:
        return 0


# save new high score to disk
def save_best(val):
    with open(best_file, "w") as f:
        json.dump({"best_score": val}, f)


# main canvas holding backgrounds, text, and embedded widgets
canvas = Canvas(root, width=900, height=550, bg=DARK, highlightthickness=0)
canvas.pack(fill="both", expand=True)

# tracking game and UI state
difficulty = None
q_num = 0
score = 0
ans = 0
submitted = False
fullscreen = False
vol = 50
best_score = load_best()
active_screen = "title"
bg_canvas_id = None
bg_photo = None
last_win_size = (0, 0)
positioned_items = []  # stores (item_id, base_x, base_y) for resizing
ans_entry = None
fb_lbl = None
q_meta_lbl = None
cont_btn = None
diff_head = None
diff_desc = None
confirm_btn = None
btn_easy = None
btn_mod = None
btn_adv = None
vol_lbl_id = None
vol_cvs_id = None


# register a canvas item using its 900x550 base coordinates
def place_item(item_id, base_x, base_y):
    w = max(1, canvas.winfo_width() or 900)
    h = max(1, canvas.winfo_height() or 550)
    positioned_items.append((item_id, base_x, base_y))
    canvas.coords(item_id, int(base_x * (w / 900)), int(base_y * (h / 550)))
    return item_id


# return the PhotoImage resized to current canvas size for the active screen
def get_scaled_bg(w, h):
    global bg_photo
    raw_map = {
        "title": title_raw,
        "help": res_raw,
        "difficulty": diff_raw,
        "question": q_raw,
        "results": res_raw,
    }
    raw = raw_map.get(active_screen, title_raw)
    bg_photo = ImageTk.PhotoImage(raw.resize((w, h)))
    return bg_photo


# redraw custom volume slider bar and knob position
def draw_slider(cvs, w, h, v):
    cvs.delete("all")
    pad = 12
    mid_y = h // 2
    end_x = max(pad + 10, w - pad)
    knob_x = pad + (max(0, min(100, v)) / 100) * (end_x - pad)

    cvs.create_line(pad, mid_y, end_x, mid_y, fill="#6B2929", width=4, capstyle="round")
    cvs.create_line(pad, mid_y, knob_x, mid_y, fill=RED_BTN, width=4, capstyle="round")
    cvs.create_rectangle(knob_x - 7, mid_y - 9, knob_x + 7, mid_y + 9, fill=CREAM, outline=DARK, width=2)


# update music volume and refresh slider/label text
def set_vol(v):
    global vol
    vol = max(0, min(100, int(round(v))))
    if audio_ok and music_ok:
        pygame.mixer.music.set_volume(vol / 100)
    if vol_lbl_id and canvas.type(vol_lbl_id) == "window":
        lbl = canvas.itemcget(vol_lbl_id, "window")
        if lbl:
            root.nametowidget(lbl).config(text=f"MUSIC: {vol}%")
    if vol_cvs_id and canvas.type(vol_cvs_id) == "window":
        cvs_name = canvas.itemcget(vol_cvs_id, "window")
        if cvs_name:
            cvs = root.nametowidget(cvs_name)
            draw_slider(cvs, max(1, cvs.winfo_width()), max(1, cvs.winfo_height()), vol)


# update background and existing item coordinates on window resize
def handle_canvas_resize(event):
    global last_win_size
    new_size = (event.width, event.height)
    if new_size == last_win_size or event.width < 50 or event.height < 50:
        return
    last_win_size = new_size

    if bg_canvas_id is not None:
        canvas.itemconfig(bg_canvas_id, image=get_scaled_bg(event.width, event.height))

    sx = event.width / 900
    sy = event.height / 550
    for item_id, base_x, base_y in positioned_items:
        canvas.coords(item_id, int(base_x * sx), int(base_y * sy))


# toggle fullscreen mode and refresh background/item layout
def toggle_fs():
    global fullscreen
    fullscreen = not fullscreen
    root.attributes("-fullscreen", fullscreen)
    root.update_idletasks()
    w = max(50, canvas.winfo_width())
    h = max(50, canvas.winfo_height())
    if bg_canvas_id is not None:
        canvas.itemconfig(bg_canvas_id, image=get_scaled_bg(w, h))
    sx = w / 900
    sy = h / 550
    for item_id, base_x, base_y in positioned_items:
        canvas.coords(item_id, int(base_x * sx), int(base_y * sy))


# close the window and stop audio cleanly
def quit_app():
    if audio_ok:
        try:
            pygame.mixer.music.stop()
            pygame.mixer.quit()
        except Exception:
            pass
    root.destroy()


# remove old canvas items and child widgets before switching pages
def clear_screen():
    global bg_canvas_id, vol_lbl_id, vol_cvs_id
    positioned_items.clear()
    canvas.delete("all")
    bg_canvas_id = None
    vol_lbl_id = None
    vol_cvs_id = None
    for widget in root.winfo_children():
        if widget != canvas:
            widget.destroy()


# draw background, fullscreen button, and music slider on the active screen
def add_top_controls():
    global vol_lbl_id, vol_cvs_id
    w = max(50, canvas.winfo_width() or 900)
    h = max(50, canvas.winfo_height() or 550)
    bg_canvas_id = canvas.create_image(0, 0, image=get_scaled_bg(w, h), anchor="nw")

    fs_btn = Button(
        root, image=fs_icon, command=toggle_fs,
        bg=RED_BTN, fg=CREAM, activebackground="#B82525",
        relief="flat", bd=0, cursor="hand2"
    )
    fs_btn.image = fs_icon
    place_item(canvas.create_window(861, 26, window=fs_btn, width=28, height=28), 861, 26)

    vol_lbl = Label(root, text=f"MUSIC: {vol}%", bg=BUTTON, fg=CREAM, font=("Georgia", 8, "bold"), bd=0)
    vol_lbl_id = place_item(canvas.create_window(700, 425, window=vol_lbl, width=150, height=22), 700, 425)

    vol_cvs = Canvas(root, width=150, height=30, bg=BUTTON, highlightthickness=1, highlightbackground=CREAM, bd=0, cursor="hand2")
    draw_slider(vol_cvs, 150, 30, vol)

    # map mouse click/drag x-position to 0-100 volume range
    def on_drag(e):
        cw = max(1, vol_cvs.winfo_width())
        set_vol(((e.x - 12) / max(1, cw - 24)) * 100)

    vol_cvs.bind("<Button-1>", on_drag)
    vol_cvs.bind("<B1-Motion>", on_drag)
    vol_cvs_id = place_item(canvas.create_window(700, 453, window=vol_cvs, width=150, height=30), 700, 453)
    return bg_canvas_id


# title screen
def show_title():
    global active_screen, bg_canvas_id, difficulty
    difficulty = None
    active_screen = "title"
    clear_screen()
    bg_canvas_id = add_top_controls()

    place_item(
        canvas.create_text(
            450, 245,
            text="Challenge yourself with 10 exciting maths\nquestions, test your problem-solving skills and\nsee how high you can score. Good luck!",
            font=("Georgia", 13), fill=CREAM, justify="center"
        ),
        450, 245
    )

    cont_btn_main = Button(root, text="C O N T I N U E", command=show_diff, bg=CREAM, fg=DARK, activebackground="#E8C5BE", activeforeground=DARK, font=("Georgia", 10), relief="flat", bd=0, cursor="hand2")
    help_btn_main = Button(root, text="H O W   T O   P L A Y", command=show_help, bg=BUTTON, fg=CREAM, activebackground=SELECTED_BG, activeforeground=CREAM, font=("Georgia", 9), relief="flat", bd=0, cursor="hand2")
    exit_btn_main = Button(root, text="E X I T", command=quit_app, bg=BUTTON, fg=CREAM, activebackground=SELECTED_BG, activeforeground=CREAM, font=("Georgia", 9), relief="flat", bd=0, cursor="hand2")
    place_item(canvas.create_window(450, 314, window=cont_btn_main, width=128, height=24), 450, 314)
    place_item(canvas.create_window(450, 346, window=help_btn_main, width=148, height=24), 450, 346)
    place_item(canvas.create_window(450, 378, window=exit_btn_main, width=128, height=24), 450, 378)


# instructions screen
def show_help():
    global active_screen, bg_canvas_id
    active_screen = "help"
    clear_screen()
    bg_canvas_id = add_top_controls()

    close_btn = Button(root, text="X", command=show_title, bg=DARK, fg=CREAM, activebackground=DARK, activeforeground=CREAM, font=("Georgia", 13, "bold"), relief="flat", bd=0, cursor="hand2")
    place_item(canvas.create_window(775, 89, window=close_btn, width=30, height=28), 775, 89)
    place_item(
        canvas.create_text(
            450, 275,
            text=(
                "1. Pick Easy, Moderate, or Advanced and press Confirm.\n\n"
                "2. Answer 10 maths questions by typing a whole number.\n\n"
                "3. Press Continue or Enter to check your answer and move on.\n\n"
                "4. Earn 10 points per right answer and beat your Best Score!"
            ),
            font=("Georgia", 13), fill=CREAM, justify="left", width=520
        ),
        450, 275
    )

    back_btn = Button(root, text="B A C K", command=show_title, bg=CREAM, fg=DARK, activebackground="#E8C5BE", activeforeground=DARK, font=("Georgia", 10), relief="flat", bd=0, cursor="hand2")
    place_item(canvas.create_window(450, 422, window=back_btn, width=128, height=24), 450, 422)


# highlight chosen difficulty and update description text
def pick_diff(level):
    global difficulty
    difficulty = level
    btn_easy.config(bg=BUTTON, activebackground=BUTTON)
    btn_mod.config(bg=BUTTON, activebackground=BUTTON)
    btn_adv.config(bg=BUTTON, activebackground=BUTTON)

    if level == "EASY":
        btn_easy.config(bg=SELECTED_BG, activebackground=SELECTED_BG)
        desc = "Practise basic addition and subtraction using single-digit numbers. Perfect for beginners!"
    elif level == "MODERATE":
        btn_mod.config(bg=SELECTED_BG, activebackground=SELECTED_BG)
        desc = "Test your multiplication and division skills using larger numbers. A good challenge!"
    else:
        btn_adv.config(bg=SELECTED_BG, activebackground=SELECTED_BG)
        desc = "Try more challenging calculations using mixed operations and order of operations."

    canvas.itemconfig(diff_head, text=level)
    canvas.itemconfig(diff_desc, text=desc)
    confirm_btn.config(state="normal", bg=CREAM, fg=DARK, activebackground="#E8C5BE", activeforeground=DARK)


# difficulty selection screen
def show_diff():
    global active_screen, bg_canvas_id, difficulty
    global diff_head, diff_desc, confirm_btn, btn_easy, btn_mod, btn_adv
    difficulty = None
    active_screen = "difficulty"
    clear_screen()
    bg_canvas_id = add_top_controls()

    close_btn = Button(root, text="X", command=show_title, bg=DARK, fg=CREAM, activebackground=DARK, activeforeground=CREAM, font=("Georgia", 13, "bold"), relief="flat", bd=0, cursor="hand2")
    place_item(canvas.create_window(775, 89, window=close_btn, width=30, height=28), 775, 89)

    btn_easy = Button(root, text="E A S Y", command=lambda: pick_diff("EASY"), bg=BUTTON, fg=CREAM, activebackground=BUTTON, activeforeground=CREAM, font=("Georgia", 12), relief="flat", bd=0, cursor="hand2")
    btn_mod = Button(root, text="M O D E R A T E", command=lambda: pick_diff("MODERATE"), bg=BUTTON, fg=CREAM, activebackground=BUTTON, activeforeground=CREAM, font=("Georgia", 11), relief="flat", bd=0, cursor="hand2")
    btn_adv = Button(root, text="A D V A N C E D", command=lambda: pick_diff("ADVANCED"), bg=BUTTON, fg=CREAM, activebackground=BUTTON, activeforeground=CREAM, font=("Georgia", 11), relief="flat", bd=0, cursor="hand2")

    place_item(canvas.create_window(279, 192, window=btn_easy, width=196, height=43), 279, 192)
    place_item(canvas.create_window(279, 274, window=btn_mod, width=196, height=43), 279, 274)
    place_item(canvas.create_window(279, 357, window=btn_adv, width=196, height=43), 279, 357)

    diff_head = place_item(canvas.create_text(625, 240, text="SELECT A LEVEL", font=("Georgia", 24), fill=CREAM), 625, 240)
    diff_desc = place_item(
        canvas.create_text(625, 320, text="Choose a difficulty on the left to see what it includes.", font=("Georgia", 14), fill=CREAM, justify="center", width=265),
        625, 320
    )

    confirm_btn = Button(root, text="C O N F I R M", command=start_quiz, bg="#6B2929", fg="#C7A7A2", activebackground="#E8C5BE", activeforeground=DARK, font=("Georgia", 10), relief="flat", bd=0, cursor="hand2", state="disabled")
    place_item(canvas.create_window(450, 451, window=confirm_btn, width=128, height=24), 450, 451)


# generate a maths question based on the selected difficulty
def next_question():
    global ans, submitted
    submitted = False

    if difficulty == "EASY":
        a, b = random.randint(1, 9), random.randint(1, 9)
        op = random.choice(["+", "-"])
        # avoid negative answers for subtraction
        if op == "-" and b > a:
            a, b = b, a
        ans = a + b if op == "+" else a - b
        txt = f"{a} {op} {b}"
    elif difficulty == "MODERATE":
        op = random.choice(["×", "÷"])
        if op == "×":
            a, b = random.randint(2, 12), random.randint(2, 12)
            ans = a * b
        else:
            # build division from multiplication so the answer is always a whole number
            b, ans = random.randint(2, 12), random.randint(2, 12)
            a = b * ans
        txt = f"{a} {op} {b}"
    else:
        a, b, c = random.randint(2, 20), random.randint(2, 12), random.randint(2, 10)
        if random.choice(["+", "×"]) == "+":
            ans = a + b * c
            txt = f"{a} + {b} × {c}"
        else:
            ans = a * b + c
            txt = f"{a} × {b} + {c}"

    show_question_screen(f"{txt} = ?")


# handle answer submission or advance to the next question
def check_ans(event=None):
    global q_num, score, submitted

    if submitted:
        q_num += 1
        if q_num > 10:
            show_results()
        else:
            next_question()
        return

    typed = ans_entry.get().strip()
    if not typed.isdigit():
        canvas.itemconfig(fb_lbl, text="Enter a whole number", fill="#E6B85C")
        return

    submitted = True
    if int(typed) == ans:
        if audio_ok and correct_sfx:
            correct_sfx.play()
        score += 10
        canvas.itemconfig(fb_lbl, text="Correct!", fill="#90D6A0")
    else:
        if audio_ok and wrong_sfx:
            wrong_sfx.play()
        canvas.itemconfig(fb_lbl, text=f"Wrong! Correct answer: {ans}", fill="#F08080")

    canvas.itemconfig(q_meta_lbl, text=f"{difficulty}     |     QUESTION {q_num} OF 10     |     SCORE: {score}")
    ans_entry.config(state="disabled")
    cont_btn.config(text="NEXT QUESTION", font=("Georgia", 8))


# active question screen with difficulty title, answer box, and feedback label
def show_question_screen(q_txt):
    global active_screen, bg_canvas_id, ans_entry, fb_lbl, q_meta_lbl, cont_btn
    active_screen = "question"
    clear_screen()
    bg_canvas_id = add_top_controls()

    close_btn = Button(root, text="X", command=show_title, bg=DARK, fg=CREAM, activebackground=DARK, activeforeground=CREAM, font=("Georgia", 13, "bold"), relief="flat", bd=0, cursor="hand2")
    place_item(canvas.create_window(775, 89, window=close_btn, width=30, height=28), 775, 89)
    place_item(canvas.create_text(450, 112, text=f"{difficulty} LEVEL", font=("Georgia", 15, "bold"), fill=CREAM), 450, 112)
    q_meta_lbl = place_item(canvas.create_text(450, 180, text=f"{difficulty}     |     QUESTION {q_num} OF 10     |     SCORE: {score}", font=("Georgia", 11), fill=CREAM), 450, 180)
    place_item(canvas.create_text(450, 237, text=q_txt, font=("Georgia", 27, "bold"), fill=CREAM), 450, 237)
    place_item(canvas.create_text(450, 327, text="Answer:", font=("Georgia", 17, "bold"), fill=CREAM), 450, 327)

    ans_entry = Entry(root, font=("Georgia", 20), justify="center", bg=BUTTON, fg=CREAM, insertbackground=CREAM, disabledbackground=BUTTON, disabledforeground="#BDAEAB", relief="flat", bd=0)
    ans_entry.bind("<Return>", check_ans)
    ans_entry.focus_set()
    place_item(canvas.create_window(450, 377, window=ans_entry, width=534, height=43), 450, 377)

    fb_lbl = place_item(canvas.create_text(450, 420, text="", font=("Georgia", 12), fill=CREAM), 450, 420)

    cont_btn = Button(root, text="C O N T I N U E", command=check_ans, bg=CREAM, fg=DARK, activebackground=CREAM, activeforeground=DARK, font=("Georgia", 10), relief="flat", bd=0, cursor="hand2")
    place_item(canvas.create_window(450, 457, window=cont_btn, width=128, height=24), 450, 457)


# reset counters and start question 1
def start_quiz():
    global q_num, score
    if difficulty is None:
        return
    q_num = 1
    score = 0
    next_question()


# final score screen with results title and best score tracking
def show_results():
    global active_screen, bg_canvas_id, best_score
    active_screen = "results"
    clear_screen()
    bg_canvas_id = add_top_controls()

    if score > best_score:
        best_score = score
        save_best(best_score)

    if score >= 90:
        msg = "Outstanding! Excellent work!"
    elif score >= 70:
        msg = "Great job! You did really well!"
    elif score >= 50:
        msg = "Good effort! Keep practising!"
    else:
        msg = "Keep practising. You can improve!"

    place_item(canvas.create_text(450, 112, text="RESULTS", font=("Georgia", 20, "bold"), fill=CREAM), 450, 112)
    place_item(canvas.create_text(450, 212, text="YOUR SCORE", font=("Georgia", 18, "bold"), fill=CREAM), 450, 212)
    place_item(canvas.create_text(450, 262, text=f"{score} / 100", font=("Georgia", 28), fill=CREAM), 450, 262)
    place_item(canvas.create_text(450, 315, text=msg, font=("Georgia", 13), fill=CREAM), 450, 315)
    place_item(canvas.create_text(442, 360, text=f"BEST SCORE: {best_score} / 100", font=("Georgia", 13), fill=CREAM), 442, 360)

    menu_btn = Button(root, text="M A I N   M E N U", command=show_title, bg=CREAM, fg=DARK, activebackground=CREAM, activeforeground=DARK, font=("Georgia", 9), relief="flat", bd=0, cursor="hand2")
    place_item(canvas.create_window(444, 402, window=menu_btn, width=128, height=24), 444, 402)


# bind resize and open title screen
canvas.bind("<Configure>", handle_canvas_resize)
show_title()
root.mainloop()