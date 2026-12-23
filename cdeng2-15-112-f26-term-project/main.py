from cmu_graphics import *

#Citation -  The locations used in drawing were found bythe help of AI in this project. (ChatGPT-6)###############
import math
import random

# color is written and set up by AI (ChatGPT-6)
FLOOR = rgb(233, 221, 198)       # Cream
CHALKBOARD = rgb(66, 95, 80)     # Dark green
WOOD = rgb(168, 119, 80)         # Brown

STUDYING = rgb(161, 180, 157)    # Sage green
EATING = rgb(213, 172, 98)       # Mustard yellow
DANGER = rgb(185, 110, 90)       # Brick red
NPC_COLOR = rgb(218, 216, 210)   # Warm gray


def onAppStart(app):
    app.screen = 'home'
    
    app.teacher = Teacher()
    app.player1 = Player('P1', 200, 410)
    app.player2 = Player('P2', 600, 190)
    
    app.foodRequiredClicks = 50

    app.stepsPerSecond = 30
    app.gameTime = 0

    app.winner = None

    app.airplane = None

def resetGame(app):
    app.player1 = Player('P1', 200, 410)
    app.player2 = Player('P2', 600, 190)
    app.teacher = Teacher()
    app.gameTime = 0
    app.winner = None

def drawHome(app):
    drawImage('images/home.png', 0, 0, width=800, height=600)


def drawRulesFood(player, x, y):
    if player.food == 'Hamburger':
        imagePath = 'images/hamburger.png'
    elif player.food == 'Chips':
        imagePath = 'images/chips.png'
    else:
        imagePath = 'images/turkey.png'
    drawImage(imagePath, x, y,width=85, height=75, align='center')

def drawRules(app):
    drawImage('images/rulesFood.png', 0, 0, width=800, height=600)

    drawRulesFood(app.player1, 182, 460)
    drawRulesFood(app.player2, 615, 460)

#Citation - This function is written and set up by AI (ChatGPT-6)###############
def drawTeacherVision(app):
    radius = 1200
    halfAngle = 30

    points = [app.teacher.x, app.teacher.y]

    for degree in range(-halfAngle, halfAngle + 1, 5):
        angle = math.radians(app.teacher.angle + degree)

        x = app.teacher.x + radius * math.cos(angle)
        y = app.teacher.y + radius * math.sin(angle)

        points.extend([x, y])

    if app.teacher.state == 'normal':
        visionColor = EATING
    else:
        visionColor = DANGER
    drawPolygon(*points, fill=visionColor, opacity=25)

#Citation - This function is written and set up by AI (ChatGPT-6)###############
def drawInspectionCircle(x, y, progress):
    radius = 20
    totalSegments = 36

    remainingSegments = int(totalSegments * (1 - progress))

    for i in range(remainingSegments):
        angle1 = math.radians(-90 + i * 10)
        angle2 = math.radians(-90 + (i + 1) * 10)

        x1 = x + radius * math.cos(angle1)
        y1 = y + radius * math.sin(angle1)

        x2 = x + radius * math.cos(angle2)
        y2 = y + radius * math.sin(angle2)

        drawLine(x1, y1, x2, y2, fill=DANGER, lineWidth=3)

def drawTeacherAlert(app):
    x = app.teacher.x + 30
    y = app.teacher.y - 35

    if app.teacher.state == 'turning':
        drawLabel('?', x, y, size=30, bold=True, fill=DANGER)

    elif app.teacher.state == 'inspecting':
        progress = app.teacher.inspectSteps / 60

        drawInspectionCircle(x, y, progress)
        drawLabel('!', x, y, size=25, bold=True, fill=DANGER)

def drawSeat(x, y, color, name):
    drawRect(x - 60, y - 45, 120, 90, fill=color, opacity=65, border=WOOD, borderWidth=2)

def drawProgressBar(x, y, progress, total):
    barWidth = 120
    barHeight = 12

    drawRect(x, y, barWidth, barHeight, fill='white', border=WOOD)

    fillWidth = barWidth * ( progress / total )
    if fillWidth > 0:
        drawRect(x, y, fillWidth, barHeight, fill=EATING)
   
    drawLabel(f'{progress}/{total}', x + barWidth / 2, y + barHeight + 12, size=12, bold=True)

def drawNoiseBar(x, y, speed):
    barWidth = 120
    barHeight = 12
    maxSpeed = 12

    drawRect(x, y, barWidth, barHeight, fill='white', border=WOOD)

    fillWidth = barWidth * min(speed / maxSpeed, 1)
    if speed > 6:
        noiseColor = DANGER
    else:
        noiseColor = STUDYING

    if fillWidth > 0:
        drawRect(x, y, fillWidth, barHeight, fill=noiseColor)

    drawLabel(f'NOISE: {speed:.1f}', x + barWidth / 2, y + barHeight + 12, size=12, bold=True) 
    
def drawChargeBar(x, y, chargeTime):
    barWidth = 120
    barHeight = 12

    drawRect(x, y, barWidth, barHeight, fill='white', border=WOOD)

    fillWidth = barWidth * min(chargeTime / 2, 1)

    if fillWidth > 0:
        drawRect(x, y, fillWidth, barHeight, fill=CHALKBOARD)

    drawLabel(f'PLANE: {min(chargeTime, 2):.1f}/2.0s', x + barWidth / 2, y + barHeight + 12, size=12, bold=True)   

def drawAirplane(app):
    if app.airplane == None:
        return
    plane = app.airplane
    progress = min(plane['time'] / 0.7, 1)
    startX = plane['startX']
    startY = plane['startY']
    targetX = plane['target'].x
    targetY = plane['target'].y
    x = startX + (targetX - startX) * progress
    y = startY + (targetY - startY) * progress
####Exempt Code#### -  from this line to the end of this function. This only contribute to how to draw the plane in a nicer way.
    y -= 35 * math.sin(math.pi * progress)
    angle = math.atan2(targetY - startY, targetX - startX)
    def point(dx, dy):
        rotatedX = dx * math.cos(angle) - dy * math.sin(angle)
        rotatedY = dx * math.sin(angle) + dy * math.cos(angle)
        return (x + rotatedX, y + rotatedY)
    tip = point(20, 0)
    topWing = point(-15, -11)
    center = point(-7, 0)
    bottomWing = point(-15, 11)
    drawPolygon(
        *tip, *topWing, *center, *bottomWing,
        fill='white',
        border=CHALKBOARD,
        borderWidth=1.5
    )
    drawLine(*tip, *center, fill=CHALKBOARD, lineWidth=1)
    fold = point(-2, 3)
    drawPolygon( *tip, *center, *bottomWing, *fold, fill=rgb(210, 220, 212))
####End of the exempt code########################################################################

def drawPlayer(player):
    if player.name == 'P1':
        character = 'boy'
    else:
        character = 'girl'

    if player.action == 'studying':
        imagePath = f'images/{character}Study.png'

    elif player.action == 'eating':
        if player.foodProgress % 2 == 0:
            imagePath = f'images/{character}Close.png'
        else:
            imagePath = f'images/{character}Open.png'

    else:
        imagePath = f'images/{character}Study.png'

    drawImage(imagePath, player.x, player.y, width=120, height=90, align='center')

def drawNPC(x, y, imagePath):
    drawImage(imagePath, x, y, width=120, height=90, align='center')

def drawTeacher(app):
    if app.teacher.state == 'normal':
        imagePath = 'images/teacher.png'
    else:
        imagePath = 'images/teacherAngry.png'
    drawImage(imagePath, app.teacher.x, app.teacher.y, width=120, height=90, align='center')

def drawFood(player):
    if player.action != 'eating':
        return

    if player.food == 'Hamburger':
        imagePath = 'images/hamburger.png'
    elif player.food == 'Chips':
        imagePath = 'images/chips.png'
    else:
        imagePath = 'images/turkey.png'

    progress = player.foodProgress / player.foodRequiredClicks

    size = 30 * (1 - progress)
    if size > 0:
        drawImage(imagePath, player.x, player.y + 25, width=size, height=size, align='center')


def drawGame(app):
    drawImage('images/game.png', 0, 0, width=800, height=600)

    drawSeat(400, 100, NPC_COLOR, 'NPC')
    drawSeat(200, 190, NPC_COLOR, '2')
    drawSeat(600, 410, NPC_COLOR, '3')
    drawSeat(400, 500, NPC_COLOR, '4')

    drawNPC(400, 100, 'images/NPC.png')
    drawNPC(200, 190, 'images/NPC.png')
    drawNPC(600, 410, 'images/NPC.png')
    drawNPC(400, 500, 'images/NPC.png')

    if app.player1.noise > 6:
        p1Color = DANGER
    elif app.player1.action == 'eating':
       p1Color = EATING
    else:
        p1Color = STUDYING

    if app.player2.noise > 6:
        p2Color = DANGER
    elif app.player2.action == 'eating':
        p2Color = EATING
    else:
        p2Color = STUDYING

    drawSeat(600, 190, p2Color, 'P2')
    drawPlayer(app.player2)
    drawFood(app.player2)
    drawProgressBar(20, 530, app.player1.foodProgress, app.player1.foodRequiredClicks)
    drawNoiseBar(20, 570, app.player1.noise)
    drawChargeBar(160, 550, app.player1.chargeTime)


    drawSeat(200, 410, p1Color, 'P1')
    drawPlayer(app.player1)
    drawFood(app.player1)
    drawProgressBar(660, 50, app.player2.foodProgress, app.player2.foodRequiredClicks)
    drawNoiseBar(660, 90, app.player2.noise)
    drawChargeBar(520, 70, app.player2.chargeTime)

    drawLabel(app.player1.food, 80, 510, size=15, bold=True)
    drawLabel(app.player2.food, 720, 30, size=15, bold=True)

    drawTeacherVision(app)
    drawTeacher(app)
    drawTeacherAlert(app)

    drawAirplane(app)


def drawResult(app):
    drawImage('images/result.png', 0, 0, width=800, height=600)

    if app.winner == 'P1':
        winnerImage = 'images/boyOpen.png'
        loserImage = 'images/girlStudy.png'
        winnerNumber = '1'
    else:
        winnerImage = 'images/girlOpen.png'
        loserImage = 'images/boyStudy.png'
        winnerNumber = '2'
    drawImage(winnerImage, 170, 315, width=170, height=128, align='center')
    drawImage(loserImage, 630, 315, width=170, height=128, align='center')
    drawLabel(winnerNumber, 493, 250, size=45, bold=True, fill=rgb(100, 55, 35))

def redrawAll(app):
    if app.screen == 'home':
        drawHome(app)
    elif app.screen == 'rules':
        drawRules(app)
    elif app.screen == 'game':
        drawGame(app)
    elif app.screen == 'result':
        drawResult(app)


def onMousePress(app, mouseX, mouseY):
    if app.screen == 'home':
        if 450 <= mouseX <= 650 and 400 <= mouseY <= 470:
            app.screen = 'rules'

    elif app.screen == 'rules':
        if 305 <= mouseX <= 495 and 500 <= mouseY <= 560:
            app.screen = 'game'

    elif app.screen == 'result':
        if 270 <= mouseX <= 540 and 455 <= mouseY <= 550:
            resetGame(app)
            app.screen = 'rules'


class Player:
    def __init__(self, name, x, y):
        self.name = name
        self.x = x
        self.y = y

        self.action = 'studying'
        self.foodProgress = 0
        self.clickTimes = []
        self.clickSpeed = 0
        
        self.seenEatingClicks = 0
        self.seenEatingSteps = 0

        self.food = random.choice(['Hamburger', 'Chips', 'Turkey'])
        if self.food == 'Hamburger':
            self.foodRequiredClicks = 50
            self.noiseMultiplier = 1.0
        elif self.food == 'Chips':
            self.foodRequiredClicks = 35
            self.noiseMultiplier = 1.5
        else:
            self.foodRequiredClicks = 70
            self.noiseMultiplier = 0.8
        self.noise = 0

        self.chargeTime = 0
        self.isCharging = False

    def eat(self,currentTime):
        self.action = 'eating'
        self.foodProgress += 1
        self.clickTimes.append(currentTime)

    def study(self):
        self.action = 'studying'
        self.isCharging = False
        self.chargeTime = 0

###Citation -  This function was created by the help of AI (ChatGPT-6)###############
    def getSpeed(self, currentTime):
        recentClicks = []

        for t in self.clickTimes:
            if currentTime - t < 1:
                recentClicks.append(t)

        self.clickTimes = recentClicks
        self.clickSpeed = len(self.clickTimes)
        self.noise = self.clickSpeed * self.noiseMultiplier

    def startCharging(self):
        if not self.isCharging:
            self.isCharging = True
            self.chargeTime = 0
            self.action = 'charging'
    
    def stopCharging(self):
        self.isCharging = False
        self.chargeTime = 0
        self.action = 'studying'

class Teacher:
    def __init__(self):
        self.x = 400
        self.y = 300
        self.angle = 0
        self.speed = 2
        self.rotationSteps = 0
        self.nextRotationChange = random.randint(60, 120)

        self.state = 'normal'
        self.targetPlayer = None

        self.inspectSteps = 0


###Citation - This function was created by the help of AI (ChatGPT-6)###############   
    def rotate(self):
        self.angle += self.speed
        self.angle %= 360

        self.rotationSteps += 1

        if self.rotationSteps >= self.nextRotationChange:
            self.speed = random.choice([-2, -1, 1, 2])
            self.rotationSteps = 0
            self.nextRotationChange = random.randint(60, 120)

    def Inspection(self, player):
        if self.state == 'normal':
            self.state = 'turning'
            self.targetPlayer = player
        elif self.state == 'turning':
            self.targetPlayer = player

###Citation -  This function was created by the help of AI (ChatGPT-6)###############
    def turnToPlayer(self):
        player = self.targetPlayer

        dx = player.x - self.x
        dy = player.y - self.y

        targetAngle = math.degrees(math.atan2(dy, dx))
        difference = (targetAngle - self.angle + 180) % 360 - 180

        turnSpeed = 5

        if abs(difference) <= turnSpeed:
            self.angle = targetAngle % 360
            self.state = 'inspecting'
        elif difference > 0:
            self.angle = (self.angle + turnSpeed) % 360
        else:
            self.angle = (self.angle - turnSpeed) % 360

    def updateInspection(self):
        self.inspectSteps += 1
        if self.inspectSteps >= 60:
            self.state = 'normal'
            self.targetPlayer = None
            self.inspectSteps = 0

###Citation - This function was created by the help of AI (ChatGPT-6)###############
    def canSee(self, player):
        dx = player.x - self.x
        dy = player.y - self.y

        targetAngle = math.degrees(math.atan2(dy, dx))
        difference = (targetAngle - self.angle + 180) % 360 - 180

        if abs(difference) <= 30:
            return True
        else:
            return False

    def airplaneAlert(self, target):
        self.state = 'turning'
        self.targetPlayer = target
        self.inspectSteps = 0
    

def onKeyPress(app, key):
    if app.screen != 'game':
        return

    if key == 'a':
        app.player1.eat(app.gameTime)
        app.player1.getSpeed(app.gameTime)
        if app.teacher.canSee(app.player1):
            app.player1.seenEatingClicks += 1
    elif key == 's':
        app.player1.study()
        app.player1.seenEatingClicks = 0

    elif key == 'j':
        app.player2.eat(app.gameTime)
        app.player2.getSpeed(app.gameTime)
        if app.teacher.canSee(app.player2):
            app.player2.seenEatingClicks += 1
    elif key == 'k':
        app.player2.study()
        app.player2.seenEatingClicks = 0
    
    elif key == 'd':
        app.player1.startCharging()
    elif key == 'l':
        app.player2.startCharging()

    if app.player1.noise > 6:
        app.teacher.Inspection(app.player1)
    if app.player2.noise > 6:
        app.teacher.Inspection(app.player2)

    if app.player1.seenEatingClicks >= 2:
        app.winner = 'P2'
        app.screen = 'result'

    elif app.player2.seenEatingClicks >= 2:
        app.winner = 'P1'
        app.screen = 'result'

def onKeyRelease(app, key):
    if app.screen != 'game':
        return
    if key == 'd':
        if app.player1.isCharging:
            if app.player1.chargeTime >= 2:
                launchAirplane(app, app.player1, app.player2)
            app.player1.stopCharging()
    elif key == 'l':
        if app.player2.isCharging:
            if app.player2.chargeTime >= 2:
                launchAirplane(app, app.player2, app.player1)
            app.player2.stopCharging()


def launchAirplane(app, player, target):
    if app.airplane != None:
        return
    app.airplane = {'startX': player.x,
        'startY': player.y,
        'target': target,
        'time': 0}

def onStep(app):
    if app.screen == 'game':
        app.gameTime += (1 / app.stepsPerSecond)

        app.player1.getSpeed(app.gameTime)
        app.player2.getSpeed(app.gameTime)

        if app.player1.isCharging:
            app.player1.chargeTime += 1 / app.stepsPerSecond
        if app.player2.isCharging:
            app.player2.chargeTime += 1 / app.stepsPerSecond

        if app.airplane != None:
            app.airplane['time'] += 1 / app.stepsPerSecond
            if app.airplane['time'] >= 0.7:
                target = app.airplane['target']
                app.airplane = None
                app.teacher.airplaneAlert(target)

        if app.teacher.state == 'normal':
            app.teacher.rotate()
        if app.teacher.state == 'turning':
            app.teacher.turnToPlayer()
        elif app.teacher.state == 'inspecting':
            app.teacher.updateInspection()

        if not app.teacher.canSee(app.player1):
            app.player1.seenEatingClicks = 0
        if not app.teacher.canSee(app.player2):
            app.player2.seenEatingClicks = 0

        if app.teacher.canSee(app.player1) and app.player1.action != 'studying':
            app.player1.seenEatingSteps += 1
        else:
            app.player1.seenEatingSteps = 0

        if app.teacher.canSee(app.player2) and app.player2.action != 'studying':
            app.player2.seenEatingSteps += 1
        else:
            app.player2.seenEatingSteps = 0

        if app.player1.seenEatingSteps >= 25:
            app.winner = 'P2'
            app.screen = 'result'

        elif app.player2.seenEatingSteps >= 25:
            app.winner = 'P1'
            app.screen = 'result'

        if app.player1.foodProgress >= app.player1.foodRequiredClicks:
            app.winner = 'P1'
            app.screen = 'result'
        elif app.player2.foodProgress >= app.player2.foodRequiredClicks:
            app.winner = 'P2'
            app.screen = 'result'

    
def main():
    runApp(width=800, height=600)

main()
