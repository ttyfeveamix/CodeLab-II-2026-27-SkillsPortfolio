from tkinter import *
from PIL import ImageTk, Image
import json
import os
import random

try:
    import pygame
    pygame.mixer.init()
    audioOk = True
except Exception:
    audioOk = False

root = Tk()
root.title("Maths Quiz")
root.geometry("900x550")
root.resizable(0, 0)

CREAM = "#F2D9D4"
DARK = "#2E0000"
BUTTON = "#4A0A0A"
SELECTED_BG = "#8B3939"
RED_BTN = "#9E1B1B"

folder = os.path.dirname(os.path.abspath(__file__))
resourceFolder = os.path.join(folder, "Resources")
imageFolder = os.path.join(resourceFolder, "Images")
audioFolder = os.path.join(resourceFolder, "Audio")
bestScoreFile = os.path.join(folder, "best_score.json")

titleRaw = Image.open(os.path.join(imageFolder, "title.png"))
difficultyRaw = Image.open(os.path.join(imageFolder, "difficulty.png"))
questionRaw = Image.open(os.path.join(imageFolder, "question.png"))
resultsRaw = Image.open(os.path.join(imageFolder, "results.png"))
fullscreenRaw = Image.open(os.path.join(imageFolder, "fullscreen.png"))
logoRaw = Image.open(os.path.join(imageFolder, "math_symbols_transparent.png")).resize((64, 64))

titleImage = ImageTk.PhotoImage(titleRaw.resize((900, 550)))
difficultyImage = ImageTk.PhotoImage(difficultyRaw.resize((900, 550)))
questionImage = ImageTk.PhotoImage(questionRaw.resize((900, 550)))
resultsImage = ImageTk.PhotoImage(resultsRaw.resize((900, 550)))
fullscreenIcon = ImageTk.PhotoImage(fullscreenRaw.resize((18, 18)))
windowLogo = ImageTk.PhotoImage(logoRaw)
root.iconphoto(True, windowLogo)

correctSfx = None
wrongSfx = None
musicOk = False

if audioOk:
    try:
        correctSfx = pygame.mixer.Sound(os.path.join(audioFolder, "correct.wav"))
        correctSfx.set_volume(0.7)
    except Exception:
        pass
    try:
        wrongSfx = pygame.mixer.Sound(os.path.join(audioFolder, "wrong.wav"))
        wrongSfx.set_volume(0.7)
    except Exception:
        pass
    try:
        pygame.mixer.music.load(os.path.join(audioFolder, "backgroundmusic.mp3"))
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
        musicOk = True
    except Exception:
        pass


def loadBestScore():
    try:
        with open(bestScoreFile, "r") as f:
            data = json.load(f)
        return data.get("best_score", 0)
    except Exception:
        return 0


def saveBestScore(newScore):
    with open(bestScoreFile, "w") as f:
        json.dump({"best_score": newScore}, f)


selectedDifficulty = None
questionNumber = 0
score = 0
correctAnswer = 0
answerSubmitted = False
isFullscreen = False
currentVolume = 50
bestScore = loadBestScore()

placedItems = []
fullscreenButtons = []
volumeControls = []


def raiseWidget(widget):
    Misc.tkraise(widget)


def redrawVolumeSlider(cvs, w, h, vol):
    cvs.delete("all")
    padX = 12
    trackY = h // 2
    trackStart = padX
    trackEnd = max(trackStart + 10, w - padX)
    ratio = max(0, min(100, vol)) / 100
    knobX = trackStart + ratio * (trackEnd - trackStart)

    cvs.create_line(trackStart, trackY, trackEnd, trackY, fill="#6B2929", width=4, capstyle="round")
    cvs.create_line(trackStart, trackY, knobX, trackY, fill=RED_BTN, width=4, capstyle="round")

    knobW = 14
    knobH = min(20, max(12, h - 8))
    cvs.create_rectangle(
        knobX - knobW / 2, trackY - knobH / 2,
        knobX + knobW / 2, trackY + knobH / 2,
        fill=CREAM, outline=DARK, width=2
    )


def applyVolume(vol):
    global currentVolume
    currentVolume = max(0, min(100, int(round(vol))))
    if audioOk and musicOk:
        pygame.mixer.music.set_volume(currentVolume / 100)

    for lbl, cvs, w, h in volumeControls:
        lbl.config(text=f"MUSIC: {currentVolume}%")
        redrawVolumeSlider(cvs, w, h, currentVolume)


def placeItem(widget, x, y, w=None, h=None):
    placedItems.append((widget, x, y, w, h))


def applyLayout(winW, winH):
    global fullscreenIcon
    sx = winW / 900
    sy = winH / 550

    for frm in allFrames:
        frm.place(x=0, y=0, width=winW, height=winH)

    for bgLbl, _ in bgLabels:
        bgLbl.place(x=0, y=0, width=winW, height=winH)

    for widget, x, y, w, h in placedItems:
        kw = {"x": int(x * sx), "y": int(y * sy)}
        if w is not None:
            kw["width"] = int(w * sx)
        if h is not None:
            kw["height"] = int(h * sy)
        widget.place(**kw)

    btnSize = max(28, int(28 * min(sx, sy)))
    iconSize = max(16, int(18 * min(sx, sy)))
    fullscreenIcon = ImageTk.PhotoImage(fullscreenRaw.resize((iconSize, iconSize)))

    btnX = winW - btnSize - int(15 * sx)
    btnY = int(12 * sy)

    for b in fullscreenButtons:
        b.config(image=fullscreenIcon)
        b.image = fullscreenIcon
        b.place(x=btnX, y=btnY, width=btnSize, height=btnSize)
        b.tkraise()

    sldW = max(140, int(150 * sx))
    sldH = max(28, int(30 * sy))
    lblH = max(20, int(22 * sy))

    cornerX = winW - sldW - int(115 * sx)
    cornerY = winH - sldH - int(82 * sy)
    lblY = cornerY - lblH - int(4 * sy)

    updated = []
    for lbl, cvs, _, _ in volumeControls:
        cvs.config(width=sldW, height=sldH)
        lbl.place(x=cornerX, y=lblY, width=sldW, height=lblH)
        cvs.place(x=cornerX, y=cornerY, width=sldW, height=sldH)
        lbl.tkraise()
        raiseWidget(cvs)
        redrawVolumeSlider(cvs, sldW, sldH, currentVolume)
        updated.append((lbl, cvs, sldW, sldH))

    volumeControls[:] = updated


def updateBackgrounds(winW, winH):
    global titleImage, difficultyImage, questionImage, resultsImage
    titleImage = ImageTk.PhotoImage(titleRaw.resize((winW, winH)))
    difficultyImage = ImageTk.PhotoImage(difficultyRaw.resize((winW, winH)))
    questionImage = ImageTk.PhotoImage(questionRaw.resize((winW, winH)))
    resultsImage = ImageTk.PhotoImage(resultsRaw.resize((winW, winH)))

    imgs = {
        "title": titleImage,
        "difficulty": difficultyImage,
        "question": questionImage,
        "results": resultsImage,
    }
    for bgLbl, key in bgLabels:
        bgLbl.config(image=imgs[key])


def toggleFullscreen():
    global isFullscreen
    isFullscreen = not isFullscreen

    if isFullscreen:
        root.resizable(1, 1)
        root.attributes("-fullscreen", True)
        root.update_idletasks()
        w = root.winfo_screenwidth()
        h = root.winfo_screenheight()
    else:
        root.attributes("-fullscreen", False)
        root.geometry("900x550")
        root.resizable(0, 0)
        w = 900
        h = 550

    updateBackgrounds(w, h)
    applyLayout(w, h)


def addFullscreenBtn(parent):
    btn = Button(
        parent, image=fullscreenIcon, command=toggleFullscreen,
        bg=RED_BTN, fg=CREAM, activebackground="#B82525", activeforeground=CREAM,
        relief="flat", bd=0, cursor="hand2"
    )
    btn.image = fullscreenIcon
    fullscreenButtons.append(btn)
    return btn


def addVolumeSlider(parent):
    lbl = Label(
        parent, text=f"MUSIC: {currentVolume}%", bg=BUTTON, fg=CREAM,
        font=("Georgia", 8, "bold"), bd=0
    )
    cvs = Canvas(
        parent, width=150, height=30, bg=BUTTON,
        highlightthickness=1, highlightbackground=CREAM, bd=0, cursor="hand2"
    )

    def updateFromMouse(event):
        w = max(1, cvs.winfo_width())
        padX = 12
        innerW = max(1, w - 2 * padX)
        pos = (event.x - padX) / innerW
        applyVolume(pos * 100)

    cvs.bind("<Button-1>", updateFromMouse)
    cvs.bind("<B1-Motion>", updateFromMouse)
    volumeControls.append((lbl, cvs, 150, 30))


def switchFrame(frame):
    frame.tkraise()
    for b in fullscreenButtons:
        b.tkraise()
    for lbl, cvs, _, _ in volumeControls:
        lbl.tkraise()
        raiseWidget(cvs)


def resetDifficulty():
    global selectedDifficulty
    selectedDifficulty = None
    btnEasy.config(bg=BUTTON, activebackground=BUTTON)
    btnModerate.config(bg=BUTTON, activebackground=BUTTON)
    btnAdvanced.config(bg=BUTTON, activebackground=BUTTON)
    confirmBtn.config(state="disabled", bg="#6B2929", fg="#C7A7A2")
    diffHeading.config(text="SELECT A LEVEL")
    diffDesc.config(text="Choose a difficulty on the left to see what it includes.")


def showTitle():
    resetDifficulty()
    switchFrame(titleFrame)


def showDifficulty():
    resetDifficulty()
    switchFrame(diffFrame)


def showHowToPlay():
    switchFrame(howToPlayFrame)


def selectDifficulty(level):
    global selectedDifficulty
    selectedDifficulty = level

    btnEasy.config(bg=BUTTON, activebackground=BUTTON)
    btnModerate.config(bg=BUTTON, activebackground=BUTTON)
    btnAdvanced.config(bg=BUTTON, activebackground=BUTTON)

    if level == "EASY":
        btnEasy.config(bg=SELECTED_BG, activebackground=SELECTED_BG)
        desc = "Practise basic addition and subtraction using single-digit numbers. Perfect for beginners!"
    elif level == "MODERATE":
        btnModerate.config(bg=SELECTED_BG, activebackground=SELECTED_BG)
        desc = "Test your multiplication and division skills using larger numbers. A good challenge!"
    else:
        btnAdvanced.config(bg=SELECTED_BG, activebackground=SELECTED_BG)
        desc = "Try more challenging calculations using mixed operations and order of operations."

    diffHeading.config(text=level)
    diffDesc.config(text=desc)
    confirmBtn.config(state="normal", bg=CREAM, fg=DARK, activebackground="#E8C5BE", activeforeground=DARK)


def createQuestion():
    if selectedDifficulty == "EASY":
        first = random.randint(1, 9)
        second = random.randint(1, 9)
        op = random.choice(["+", "-"])
        if op == "-" and second > first:
            first, second = second, first
        ans = first + second if op == "+" else first - second
        qText = f"{first} {op} {second}"
    elif selectedDifficulty == "MODERATE":
        op = random.choice(["×", "÷"])
        if op == "×":
            first = random.randint(2, 12)
            second = random.randint(2, 12)
            ans = first * second
        else:
            second = random.randint(2, 12)
            ans = random.randint(2, 12)
            first = second * ans
        qText = f"{first} {op} {second}"
    else:
        first = random.randint(2, 20)
        second = random.randint(2, 12)
        third = random.randint(2, 10)
        op = random.choice(["+", "×"])
        if op == "+":
            ans = first + second * third
            qText = f"{first} + {second} × {third}"
        else:
            ans = first * second + third
            qText = f"{first} × {second} + {third}"

    return qText, ans


def loadQuestion():
    global correctAnswer, answerSubmitted
    answerSubmitted = False

    qText, correctAnswer = createQuestion()
    qLevelLbl.config(text=selectedDifficulty)
    qMetaLbl.config(text=f"QUESTION {questionNumber} OF 10     |     SCORE: {score}")
    qTextLbl.config(text=f"{qText} = ?")
    feedbackLbl.config(text="")

    answerBox.config(state="normal")
    answerBox.delete(0, END)
    answerBox.focus_set()
    continueBtn.config(text="C O N T I N U E", font=("Georgia", 10))


def startQuiz():
    global questionNumber, score
    if selectedDifficulty is None:
        return

    questionNumber = 1
    score = 0
    loadQuestion()
    switchFrame(qFrame)


def checkAnswer(event=None):
    global questionNumber, score, answerSubmitted

    if answerSubmitted:
        questionNumber += 1
        if questionNumber > 10:
            showResults()
            switchFrame(resFrame)
        else:
            loadQuestion()
        return

    typed = answerBox.get().strip()
    if not typed.isdigit():
        feedbackLbl.config(text="Enter a whole number", fg="#E6B85C")
        return

    userAnswer = int(typed)
    answerSubmitted = True

    if userAnswer == correctAnswer:
        if audioOk and correctSfx:
            correctSfx.play()
        score += 10
        feedbackLbl.config(text="Correct!", fg="#90D6A0")
    else:
        if audioOk and wrongSfx:
            wrongSfx.play()
        feedbackLbl.config(text=f"Wrong! Correct answer: {correctAnswer}", fg="#F08080")

    qMetaLbl.config(text=f"QUESTION {questionNumber} OF 10     |     SCORE: {score}")
    answerBox.config(state="disabled")
    continueBtn.config(text="NEXT QUESTION", font=("Georgia", 8))


def showResults():
    global bestScore

    if score > bestScore:
        bestScore = score
        saveBestScore(bestScore)

    if score >= 90:
        msg = "Outstanding! Excellent work!"
    elif score >= 70:
        msg = "Great job! You did really well!"
    elif score >= 50:
        msg = "Good effort! Keep practising!"
    else:
        msg = "Keep practising. You can improve!"

    resScoreLbl.config(text=f"{score} / 100")
    resMsgLbl.config(text=msg)
    resBestLbl.config(text=f"BEST SCORE: {bestScore} / 100")


allFrames = []
bgLabels = []

# --- Frame 1: Title ---
titleFrame = Frame(root, width=900, height=550)
allFrames.append(titleFrame)
titleBg = Label(titleFrame, image=titleImage, bd=0)
bgLabels.append((titleBg, "title"))

tTitle = Label(titleFrame, text="M A T H S   Q U I Z", font=("Georgia", 27), bg=DARK, fg=CREAM)
placeItem(tTitle, 250, 78, 400, 48)

tIntro = Label(
    titleFrame,
    text="Challenge yourself with 10 exciting maths\nquestions, test your problem-solving skills and\nsee how high you can score. Good luck!",
    font=("Georgia", 13), bg=DARK, fg=CREAM, wraplength=390
)
placeItem(tIntro, 245, 215, 410, 85)

tContBtn = Button(
    titleFrame, text="C O N T I N U E", command=showDifficulty,
    bg=CREAM, fg=DARK, activebackground="#E8C5BE", activeforeground=DARK,
    font=("Georgia", 10), relief="flat", bd=0, cursor="hand2"
)
placeItem(tContBtn, 386, 312, 128, 24)

tHelpBtn = Button(
    titleFrame, text="H O W   T O   P L A Y", command=showHowToPlay,
    bg=BUTTON, fg=CREAM, activebackground=SELECTED_BG, activeforeground=CREAM,
    font=("Georgia", 9), relief="flat", bd=0, cursor="hand2"
)
placeItem(tHelpBtn, 376, 344, 148, 24)

addFullscreenBtn(titleFrame)
addVolumeSlider(titleFrame)


# --- Frame 2: How to Play ---
howToPlayFrame = Frame(root, width=900, height=550)
allFrames.append(howToPlayFrame)
helpBg = Label(howToPlayFrame, image=resultsImage, bd=0)
bgLabels.append((helpBg, "results"))

hCloseBtn = Button(
    howToPlayFrame, text="X", command=showTitle,
    bg=DARK, fg=CREAM, activebackground=DARK, activeforeground=CREAM,
    font=("Georgia", 13, "bold"), relief="flat", bd=0, cursor="hand2"
)
placeItem(hCloseBtn, 760, 75, 30, 28)

hTitle = Label(howToPlayFrame, text="H O W   T O   P L A Y", font=("Georgia", 25), bg=DARK, fg=CREAM)
placeItem(hTitle, 230, 70, 440, 48)

hBody = Label(
    howToPlayFrame,
    text=(
        "1. Pick Easy, Moderate, or Advanced and press Confirm.\n\n"
        "2. Answer 10 maths questions by typing a whole number.\n\n"
        "3. Press Continue or Enter to check your answer and move on.\n\n"
        "4. Earn 10 points per right answer and beat your Best Score!"
    ),
    font=("Georgia", 13), bg=DARK, fg=CREAM, justify="left", wraplength=520
)
placeItem(hBody, 185, 165, 530, 220)

hBackBtn = Button(
    howToPlayFrame, text="B A C K", command=showTitle,
    bg=CREAM, fg=DARK, activebackground="#E8C5BE", activeforeground=DARK,
    font=("Georgia", 10), relief="flat", bd=0, cursor="hand2"
)
placeItem(hBackBtn, 386, 410, 128, 24)

addFullscreenBtn(howToPlayFrame)
addVolumeSlider(howToPlayFrame)


# --- Frame 3: Difficulty ---
diffFrame = Frame(root, width=900, height=550)
allFrames.append(diffFrame)
diffBg = Label(diffFrame, image=difficultyImage, bd=0)
bgLabels.append((diffBg, "difficulty"))

dCloseBtn = Button(
    diffFrame, text="X", command=showTitle,
    bg=DARK, fg=CREAM, activebackground=DARK, activeforeground=CREAM,
    font=("Georgia", 13, "bold"), relief="flat", bd=0, cursor="hand2"
)
placeItem(dCloseBtn, 760, 75, 30, 28)

dTitle = Label(diffFrame, text="D I F F I C U L T Y   S E L E C T I O N", font=("Georgia", 18), bg=DARK, fg=CREAM)
placeItem(dTitle, 250, 88, 400, 36)

btnEasy = Button(
    diffFrame, text="E A S Y", command=lambda: selectDifficulty("EASY"),
    bg=BUTTON, fg=CREAM, activebackground=BUTTON, activeforeground=CREAM,
    font=("Georgia", 12), relief="flat", bd=0, cursor="hand2"
)
placeItem(btnEasy, 181, 171, 196, 43)

btnModerate = Button(
    diffFrame, text="M O D E R A T E", command=lambda: selectDifficulty("MODERATE"),
    bg=BUTTON, fg=CREAM, activebackground=BUTTON, activeforeground=CREAM,
    font=("Georgia", 11), relief="flat", bd=0, cursor="hand2"
)
placeItem(btnModerate, 181, 253, 196, 43)

btnAdvanced = Button(
    diffFrame, text="A D V A N C E D", command=lambda: selectDifficulty("ADVANCED"),
    bg=BUTTON, fg=CREAM, activebackground=BUTTON, activeforeground=CREAM,
    font=("Georgia", 11), relief="flat", bd=0, cursor="hand2"
)
placeItem(btnAdvanced, 181, 336, 196, 43)

diffHeading = Label(diffFrame, text="SELECT A LEVEL", font=("Georgia", 24), bg=DARK, fg=CREAM)
placeItem(diffHeading, 475, 215, 300, 50)

diffDesc = Label(
    diffFrame, text="Choose a difficulty on the left to see what it includes.",
    font=("Georgia", 14), bg=DARK, fg=CREAM, wraplength=265
)
placeItem(diffDesc, 480, 260, 290, 120)

confirmBtn = Button(
    diffFrame, text="C O N F I R M", command=startQuiz,
    bg="#6B2929", fg="#C7A7A2", activebackground="#E8C5BE", activeforeground=DARK,
    font=("Georgia", 10), relief="flat", bd=0, cursor="hand2", state="disabled"
)
placeItem(confirmBtn, 386, 439, 128, 24)

addFullscreenBtn(diffFrame)
addVolumeSlider(diffFrame)


# --- Frame 4: Question ---
qFrame = Frame(root, width=900, height=550)
allFrames.append(qFrame)
qBg = Label(qFrame, image=questionImage, bd=0)
bgLabels.append((qBg, "question"))

qCloseBtn = Button(
    qFrame, text="X", command=showTitle,
    bg=DARK, fg=CREAM, activebackground=DARK, activeforeground=CREAM,
    font=("Georgia", 13, "bold"), relief="flat", bd=0, cursor="hand2"
)
placeItem(qCloseBtn, 760, 75, 30, 28)

qLevelLbl = Label(qFrame, text="", font=("Georgia", 25, "bold"), bg=DARK, fg=CREAM)
placeItem(qLevelLbl, 300, 78, 300, 40)

qMetaLbl = Label(qFrame, text="", font=("Georgia", 11), bg=DARK, fg=CREAM)
placeItem(qMetaLbl, 250, 145, 400, 25)

qTextLbl = Label(qFrame, text="", font=("Georgia", 27, "bold"), bg=DARK, fg=CREAM)
placeItem(qTextLbl, 250, 210, 400, 55)

qAnsLbl = Label(qFrame, text="Answer:", font=("Georgia", 17, "bold"), bg=DARK, fg=CREAM)
placeItem(qAnsLbl, 350, 310, 200, 35)

answerBox = Entry(
    qFrame, font=("Georgia", 20), justify="center",
    bg=BUTTON, fg=CREAM, insertbackground=CREAM,
    disabledbackground=BUTTON, disabledforeground="#BDAEAB",
    relief="flat", bd=0
)
placeItem(answerBox, 183, 356, 534, 43)
answerBox.bind("<Return>", checkAnswer)

feedbackLbl = Label(qFrame, text="", font=("Georgia", 12), bg=DARK, fg=CREAM)
placeItem(feedbackLbl, 250, 408, 400, 24)

continueBtn = Button(
    qFrame, text="C O N T I N U E", command=checkAnswer,
    bg=CREAM, fg=DARK, activebackground=CREAM, activeforeground=DARK,
    font=("Georgia", 10), relief="flat", bd=0, cursor="hand2"
)
placeItem(continueBtn, 386, 445, 128, 24)

addFullscreenBtn(qFrame)
addVolumeSlider(qFrame)


# --- Frame 5: Results ---
resFrame = Frame(root, width=900, height=550)
allFrames.append(resFrame)
resBg = Label(resFrame, image=resultsImage, bd=0)
bgLabels.append((resBg, "results"))

rTitle = Label(resFrame, text="QUIZ COMPLETED!", font=("Georgia", 27), bg=DARK, fg=CREAM)
placeItem(rTitle, 230, 70, 440, 50)

rSub = Label(resFrame, text="YOUR SCORE", font=("Georgia", 18, "bold"), bg=DARK, fg=CREAM)
placeItem(rSub, 300, 195, 300, 35)

resScoreLbl = Label(resFrame, text="0 / 100", font=("Georgia", 28), bg=DARK, fg=CREAM)
placeItem(resScoreLbl, 300, 235, 300, 55)

resMsgLbl = Label(resFrame, text="", font=("Georgia", 13), bg=DARK, fg=CREAM)
placeItem(resMsgLbl, 230, 300, 440, 30)

resBestLbl = Label(resFrame, text=f"BEST SCORE: {bestScore} / 100", font=("Georgia", 13), bg=DARK, fg=CREAM)
placeItem(resBestLbl, 292, 345, 300, 30)

rMenuBtn = Button(
    resFrame, text="M A I N   M E N U", command=showTitle,
    bg=CREAM, fg=DARK, activebackground=CREAM, activeforeground=DARK,
    font=("Georgia", 9), relief="flat", bd=0, cursor="hand2"
)
placeItem(rMenuBtn, 380, 390, 128, 24)

addFullscreenBtn(resFrame)
addVolumeSlider(resFrame)


applyLayout(900, 550)
switchFrame(titleFrame)
root.mainloop()