
import tkinter as tk
import random
import os
import json

# ---------------- WINDOW SETUP ----------------

window = tk.Tk()
window.title("Maths Quiz")
window.geometry("900x550")
window.resizable(False, False)

folder = os.path.dirname(os.path.abspath(__file__))

imageFolder = os.path.join(folder, "Images")

titleImage = tk.PhotoImage(file=os.path.join(imageFolder, "title.png"))
difficultyImage = tk.PhotoImage(file=os.path.join(imageFolder, "difficulty.png"))
questionImage = tk.PhotoImage(file=os.path.join(imageFolder, "question.png"))
resultsImage = tk.PhotoImage(file=os.path.join(imageFolder, "results.png"))

background = tk.Label(window, image=titleImage, bd=0)
background.place(x=0, y=0, width=900, height=550)

CREAM = "#F2D9D4"
DARK = "#2E0000"
BUTTON = "#4A0A0A"

widgets = []
difficultyInfoWidgets = []
difficultyButtons = {}

selectedDifficulty = None
questionNumber = 0
score = 0
correctAnswer = 0
answerSubmitted = False

bestScoreFile = os.path.join(folder, "best_score.json")


# ---------------- BEST SCORE ----------------

def loadBestScore():

    try:
        with open(bestScoreFile, "r") as file:
            data = json.load(file)

        return data.get("best_score", 0)

    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return 0


def saveBestScore(newScore):

    data = {"best_score": newScore}

    with open(bestScoreFile, "w") as file:
        json.dump(data, file)


bestScore = loadBestScore()


# ---------------- HELPER FUNCTIONS ----------------

def clearPage():

    for widget in widgets:
        widget.destroy()

    widgets.clear()
    difficultyInfoWidgets.clear()


def changeBackground(image):

    background.config(image=image)


def addLabel(text, x, y, width, height,
             font=("Georgia", 16), colour=CREAM):

    label = tk.Label(
        window,
        text=text,
        font=font,
        bg=DARK,
        fg=colour,
        bd=0,
        justify="center"
    )

    label.place(x=x, y=y, width=width, height=height)
    widgets.append(label)

    return label


def addButton(text, command, x, y, width, height,
              bg=BUTTON, fg=CREAM, font=("Georgia", 12)):

    button = tk.Button(
        window,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=bg,
        activeforeground=fg,
        font=font,
        relief="flat",
        bd=0,
        highlightthickness=0,
        cursor="hand2"
    )

    button.place(x=x, y=y, width=width, height=height)
    widgets.append(button)

    return button


def addMenuX():

    addButton(
        "X",
        showTitle,
        760, 75, 30, 28,
        bg=DARK,
        fg=CREAM,
        font=("Georgia", 13, "bold")
    )


# ---------------- TITLE PAGE ----------------

def showTitle():

    clearPage()
    changeBackground(titleImage)

    addLabel(
        "M A T H S   Q U I Z",
        250, 78, 400, 48,
        ("Georgia", 27)
    )

    intro = addLabel(
        "Challenge yourself with 10 exciting maths\n"
        "questions, test your problem-solving skills and\n"
        "see how high you can score. Good luck!",
        245, 225, 410, 90,
        ("Georgia", 13)
    )

    intro.config(wraplength=390)

    addButton(
        "C O N T I N U E",
        showDifficulty,
        386, 332, 128, 24,
        bg=CREAM,
        fg=DARK,
        font=("Georgia", 10)
    )


# ---------------- DIFFICULTY PAGE ----------------

def showDifficulty():

    global selectedDifficulty
    global difficultyButtons
    global confirmButton

    clearPage()
    changeBackground(difficultyImage)

    selectedDifficulty = None
    difficultyButtons = {}

    addMenuX()

    addLabel(
        "D I F F I C U L T Y   S E L E C T I O N",
        250, 88, 400, 36,
        ("Georgia", 18)
    )

    difficultyButtons["EASY"] = addButton(
        "E A S Y",
        lambda: selectDifficulty("EASY"),
        181, 171, 196, 43,
        font=("Georgia", 12)
    )

    difficultyButtons["MODERATE"] = addButton(
        "M O D E R A T E",
        lambda: selectDifficulty("MODERATE"),
        181, 253, 196, 43,
        font=("Georgia", 11)
    )

    difficultyButtons["ADVANCED"] = addButton(
        "A D V A N C E D",
        lambda: selectDifficulty("ADVANCED"),
        181, 336, 196, 43,
        font=("Georgia", 11)
    )

    updateDifficultyText()

    confirmButton = addButton(
        "C O N F I R M",
        startQuiz,
        386, 439, 128, 24,
        bg="#6B2929",
        fg="#C7A7A2",
        font=("Georgia", 10)
    )

    confirmButton.config(state="disabled")


def selectDifficulty(level):

    global selectedDifficulty

    selectedDifficulty = level

    for name, button in difficultyButtons.items():

        if name == level:
            button.config(
                bg="#8B3939",
                activebackground="#8B3939"
            )

        else:
            button.config(
                bg=BUTTON,
                activebackground=BUTTON
            )

    confirmButton.config(
        state="normal",
        bg=CREAM,
        fg=DARK,
        activebackground="#E8C5BE",
        activeforeground=DARK
    )

    updateDifficultyText()


def updateDifficultyText():

    for item in difficultyInfoWidgets:

        item.destroy()

        if item in widgets:
            widgets.remove(item)

    difficultyInfoWidgets.clear()

    descriptions = {
        "EASY":
            "Practise basic addition and subtraction "
            "using single-digit numbers. Perfect for beginners!",

        "MODERATE":
            "Test your multiplication and division "
            "skills using larger numbers. A good challenge!",

        "ADVANCED":
            "Try more challenging calculations using "
            "mixed operations and order of operations."
    }

    if selectedDifficulty is None:

        headingText = "SELECT A LEVEL"

        descriptionText = (
            "Choose a difficulty on the left "
            "to see what it includes."
        )

    else:

        headingText = selectedDifficulty
        descriptionText = descriptions[selectedDifficulty]

    heading = addLabel(
        headingText,
        475, 215, 300, 50,
        ("Georgia", 24)
    )

    description = addLabel(
        descriptionText,
        480, 260, 290, 120,
        ("Georgia", 14)
    )

    description.config(wraplength=265)

    difficultyInfoWidgets.extend([heading, description])


# ---------------- QUESTION GENERATOR ----------------

def createQuestion():

    if selectedDifficulty == "EASY":

        first = random.randint(1, 9)
        second = random.randint(1, 9)

        operation = random.choice(["+", "-"])

        if operation == "-" and second > first:
            first, second = second, first

        if operation == "+":
            answer = first + second
        else:
            answer = first - second

        question = str(first) + " " + operation + " " + str(second)

    elif selectedDifficulty == "MODERATE":

        operation = random.choice(["×", "÷"])

        if operation == "×":

            first = random.randint(2, 12)
            second = random.randint(2, 12)

            answer = first * second

        else:

            second = random.randint(2, 12)
            answer = random.randint(2, 12)

            first = second * answer

        question = str(first) + " " + operation + " " + str(second)

    else:

        first = random.randint(2, 20)
        second = random.randint(2, 12)
        third = random.randint(2, 10)

        operation = random.choice(["+", "×"])

        if operation == "+":

            answer = first + second * third

            question = (
                str(first) + " + " +
                str(second) + " × " +
                str(third)
            )

        else:

            answer = first * second + third

            question = (
                str(first) + " × " +
                str(second) + " + " +
                str(third)
            )

    return question, answer


# ---------------- START QUIZ ----------------

def startQuiz():

    global questionNumber, score

    if selectedDifficulty is None:
        return

    questionNumber = 0
    score = 0

    showQuestion()


# ---------------- QUESTION PAGE ----------------

def showQuestion():

    global questionNumber
    global correctAnswer
    global answerSubmitted

    questionNumber += 1
    answerSubmitted = False

    if questionNumber > 10:
        showResults()
        return

    clearPage()
    changeBackground(questionImage)

    addMenuX()

    questionText, correctAnswer = createQuestion()

    addLabel(
        selectedDifficulty,
        300, 78, 300, 40,
        ("Georgia", 25, "bold")
    )

    addLabel(
        "QUESTION " + str(questionNumber) +
        " OF 10     |     SCORE: " + str(score),
        250, 145, 400, 25,
        ("Georgia", 11)
    )

    addLabel(
        questionText + " = ?",
        250, 210, 400, 55,
        ("Georgia", 27, "bold")
    )

    addLabel(
        "Answer:",
        350, 310, 200, 35,
        ("Georgia", 17, "bold")
    )

    answerBox = tk.Entry(
        window,
        font=("Georgia", 20),
        justify="center",
        bg=BUTTON,
        fg=CREAM,
        insertbackground=CREAM,
        disabledbackground=BUTTON,
        disabledforeground="#BDAEAB",
        relief="flat",
        bd=0
    )

    answerBox.place(
        x=183, y=356,
        width=534, height=43
    )

    widgets.append(answerBox)
    answerBox.focus_set()

    feedbackLabel = addLabel(
        "",
        250, 408, 400, 24,
        ("Georgia", 12)
    )

    continueButton = addButton(
        "C O N T I N U E",
        lambda: checkAnswer(
            answerBox,
            feedbackLabel,
            continueButton
        ),
        386, 445, 128, 24,
        bg=CREAM,
        fg=DARK,
        font=("Georgia", 10)
    )

    answerBox.bind(
        "<Return>",
        lambda event: checkAnswer(
            answerBox,
            feedbackLabel,
            continueButton
        )
    )


# ---------------- CHECK ANSWER ----------------

def checkAnswer(answerBox, feedbackLabel, continueButton):

    global score, answerSubmitted

    if answerSubmitted:
        showQuestion()
        return

    typedAnswer = answerBox.get().strip()

    if not typedAnswer.isdigit():

        feedbackLabel.config(
            text="Enter a whole number",
            fg="#E6B85C"
        )

        return

    userAnswer = int(typedAnswer)

    answerSubmitted = True

    if userAnswer == correctAnswer:

        score += 10

        feedbackLabel.config(
            text="Correct!",
            fg="#90D6A0"
        )

    else:

        feedbackLabel.config(
            text="Wrong! Correct answer: " + str(correctAnswer),
            fg="#F08080"
        )

    answerBox.config(state="disabled")

    continueButton.config(
        text="NEXT QUESTION",
        font=("Georgia", 8)
    )


# ---------------- RESULTS PAGE ----------------

def showResults():

    global bestScore

    clearPage()

    # Use the separate results PNG background
    changeBackground(resultsImage)

    if score > bestScore:

        bestScore = score
        saveBestScore(bestScore)

    if score >= 90:
        resultMessage = "Outstanding! Excellent work!"

    elif score >= 70:
        resultMessage = "Great job! You did really well!"

    elif score >= 50:
        resultMessage = "Good effort! Keep practising!"

    else:
        resultMessage = "Keep practising. You can improve!"

    addLabel(
        "QUIZ COMPLETED!",
        230, 70, 440, 50,
        ("Georgia", 27)
    )

    addLabel(
        "YOUR SCORE",
        300, 195, 300, 35,
        ("Georgia", 18, "bold")
    )

    addLabel(
        str(score) + " / 100",
        300, 235, 300, 55,
        ("Georgia", 28)
    )

    addLabel(
        resultMessage,
        230, 300, 440, 30,
        ("Georgia", 13)
    )

    addLabel(
        "BEST SCORE: " + str(bestScore) + " / 100",
        292, 345, 300, 30,
        ("Georgia", 13)
    )

    addButton(
        "M A I N   M E N U",
        showTitle,
        380, 390, 128, 24,
        bg=CREAM,
        fg=DARK,
        font=("Georgia", 9)
    )


# ---------------- RUN QUIZ ----------------

showTitle()

window.mainloop()
