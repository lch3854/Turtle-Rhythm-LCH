import turtle
import time
import os

# 게임 화면과 글씨를 그리는 거북이
screen = turtle.Screen()
screen.setup(700, 500)
screen.title('Turtle Rhythm')
screen.bgcolor('lightblue')
screen.tracer(0)
pen = turtle.Turtle(visible=False)
pen.penup()
players = []
for i in range(4):
    t = turtle.Turtle('turtle', visible=False)
    t.penup()
    t.color('green' if i < 3 else 'orange')
    t.shapesize(2, 2)
    t.setheading(90)
    t.goto(-240 + i * 160, -80)
    players.append(t)

page = 'home'
score = rounds = 0
interval = 0.8  # 박자 간격(초)
target = 0
active = False
held = False
record_file = os.path.join(os.path.dirname(__file__), 'scores.txt')

# 원하는 좌표에 글씨 쓰기
def text(x, y, message, size=18, color='black'):
    pen.goto(x, y)
    pen.color(color)
    pen.write(message, align='center', font=('Malgun Gothic', size, 'normal'))

def clear(new_page):
    global page
    page = new_page
    pen.clear()
    for t in players:
        t.hideturtle()
        t.sety(-80)

def home():
    clear('home')
    text(0, 150, 'TURTLE RHYTHM', 30, 'darkgreen')
    text(250, 195, '[ 점수 기록 ]', 15)
    text(0, 30, '[ 시작하기 ]', 22, 'darkgreen')
    text(0, -40, '[ 종료 ]', 22, 'darkgreen')
    screen.update()

def records():
    clear('records')
    text(0, 150, '점수 기록', 28)
    if os.path.exists(record_file):
        with open(record_file, 'r', encoding='utf-8') as f:
            scores = f.read().splitlines()
        for i, s in enumerate(scores[-8:][::-1]):
            text(0, 105 - i * 32, s + ' / 100점', 16)
    else:
        text(0, 40, '아직 기록이 없습니다.')
    text(0, -210, '[ 홈으로 ]', 22, 'darkgreen')
    screen.update()

def ready():
    global score, rounds
    score = rounds = 0
    clear('ready')
    text(0, 120, '동료 거북이들의 박자를 기억하세요!')
    text(0, 55, '네 번째 박자에 SPACE를 누르세요.')
    text(0, -10, '총 10라운드 / 최대 100점')
    text(0, -90, 'SPACE를 눌러 시작', 24, 'darkgreen')
    text(0, -210, '[ 홈으로 ]', 22, 'darkgreen')
    screen.update()

# 마우스 클릭 좌표에 따라 화면 이동
def click(x, y):
    if page == 'home':
        if 175 < x < 325 and 185 < y < 230:
            records()
        elif abs(x) < 100 and 20 < y < 65:
            ready()
        elif abs(x) < 100 and -50 < y < 0:
            screen.bye()
    elif page in ('records', 'ready', 'result'):
        if abs(x) < 100 and -220 < y < -170:
            home()

def stage(message='', beat=0):
    pen.clear()
    text(0, 180, 'ROUND ' + str(rounds) + ' / 10', 22)
    text(0, 140, 'SCORE : ' + str(score))
    for i in range(4):
        text(-240 + i * 160, 65, '●' if beat == i+1 else '○', 30)
        text(-240 + i * 160, -145, '동료 ' + str(i+1) if i < 3 else '나')
    text(0, -10, message, 22, 'darkgreen')
    text(0, -210, '네 번째 박자에 SPACE!')
    screen.update()

# 거북이를 위로 이동시켰다가 다시 내려오게 하기
def jump(i):
    players[i].sety(-45)
    screen.update()
    screen.ontimer(lambda: land(i), 180)

def land(i):
    players[i].sety(-80)
    screen.update()

def cue(i, number):
    if active and rounds == number:
        stage(beat=i+1)
        jump(i)

def start_round():
    global page, rounds, target, active
    page = 'game'
    rounds += 1
    for t in players:
        t.showturtle()
    active = True
    target = time.perf_counter() + interval * 3
    cue(0, rounds)
    number = rounds
    for i in range(1, 3):
        screen.ontimer(lambda i=i: cue(i, number), int(interval * i * 1000))
    screen.ontimer(lambda: timeout(number), int((interval * 3 + 0.25) * 1000))

def timeout(number):
    if active and rounds == number:
        judge(1)

# 목표 시간과 입력 시간의 차이에 따라 점수 계산
def judge(error):
    global score, active
    active = False
    if error <= 0.08:
        point, message = 10, '훌륭해요!'
    elif error <= 0.16:
        point, message = 7, '아쉬워요!'
    elif error <= 0.25:
        point, message = 4, '다시 맞춰봐요!'
    else:
        point, message = 0, '에구구..'
    score += point
    stage(message + ' +' + str(point) + '점', 4)
    screen.ontimer(result if rounds == 10 else start_round, 1100)

def space():
    global held
    if held:
        return
    held = True
    if page == 'ready':
        start_round()
    elif page == 'game' and active:
        error = abs(time.perf_counter() - target)
        jump(3)
        judge(error)

def release():
    global held
    held = False

def result():
    clear('result')
    text(0, 100, '게임 종료!', 30)
    text(0, 20, '최종 점수 : ' + str(score) + ' / 100', 24)
    with open(record_file, 'a', encoding='utf-8') as f:
        f.write(str(score) + '\n')
    text(0, -210, '[ 홈으로 ]', 22, 'darkgreen')
    screen.update()

screen.onclick(click)
screen.onkeypress(space, 'space')
screen.onkeyrelease(release, 'space')
screen.listen()
home()
screen.mainloop()
