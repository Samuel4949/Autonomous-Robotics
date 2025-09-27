from irobot_edu_sdk.backend.bluetooth import Bluetooth
from irobot_edu_sdk.robots import event, hand_over, Color, Robot, Root, Create3
from irobot_edu_sdk.music import Note

import math as m

# robot is the instance of the robot that will allow us to call its methods and to define events with the @event decorator.
robot = Create3(Bluetooth("MARIA-BOT"))  # Will connect to the first robot found.
BUTTON_TOUCHED = False
HAS_COLLIDED = False
HAS_REALIGNED = False
HAS_FOUND_OBSTACLE = False
SENSOR2CHECK = 0
HAS_ARRIVED = False
DESTINATION = (-20, 80)
ARRIVAL_THRESHOLD = 5
IR_ANGLES = [-65.3, -38.0, -20.0, -3.0, 14.25, 34.0, 65.3]

# Implementation for fail-safe robots
# EITHER BUTTON
@event(robot.when_touched, [True, True])  # User buttons: [(.), (..)]
async def when_either_button_touched(robot):
    global BUTTON_TOUCHED
    BUTTON_TOUCHED = True

# EITHER BUMPER
@event(robot.when_bumped, [True, True])  # [left, right]
async def when_either_bumped(robot):
    global BUTTON_TOUCHED
    BUTTON_TOUCHED = True

# ==========================================================

# Helper Functions
def getMinProxApproachAngle(readings):
    IR_ANGLES = [-65.3, -38.0, -20.0, -3.0, 14.25, 34.0, 65.3]
    closest = 100000
    closestSensor = 0
    for i in range(len(readings)):
        proximity = 4095/(readings[i] +1)
        if proximity < closest:
            closest = round(proximity,3)
            closestSensor = IR_ANGLES[i]
    return closest, closestSensor

# function 2
def getCorrectionAngle(heading):
    heading = int(heading)
    return heading - 90

# function 3
def getAngleToDestination(currentPosition, destination):
    cX, cY = currentPosition
    dX, dY = destination
    destinationOp = dX - cX
    destinationAdj = dY - cY
    destinationHyp = m.sqrt((destinationAdj**2 + destinationOp**2))
    angle = m.acos(destinationAdj/destinationHyp)
    if destinationOp < 0:
        return -1*int(m.degrees(angle))
    else:
        return int(m.degrees(angle))

# function 4 
def checkPositionArrived(currentPosition,destination,threshold):
    x,y = currentPosition
    x2,y2 = destination
    distance = m.sqrt((x2-x)**2+(y2-y)**2)
    if distance <= threshold:
        return True
    else:
        return False

# function 5
async def realignRobot(robot):
    global HAS_FOUND_OBSTACLE
    HAS_FOUND_OBSTACLE = False
    global BUTTON_TOUCHED
    cPosition = await robot.get_position()
    correction = getCorrectionAngle(cPosition.heading)
    await robot.turn_right(correction)
    angle = getAngleToDestination((cPosition.x, cPosition.y), DESTINATION)
    await robot.turn_right(angle)
    
# === MOVE TO GOAL
async def moveTowardGoal(robot):
    global SENSOR2CHECK
    global HAS_REALIGNED
    global HAS_FOUND_OBSTACLE
    global HAS_ARRIVED
    global BUTTON_TOUCHED
    IR_ANGLES = [-65.3, -38.0, -20.0, -3.0, 14.25, 34.0, 65.3]
    closestDistance, closestAngle = getMinProxApproachAngle((await robot.get_ir_proximity()).sensors)
    await robot.set_wheel_speeds(10,10)
    pos = await robot.get_position()
    robotPos = (pos.x,pos.y)
    while closestDistance > 20 and not HAS_ARRIVED:
        closestDistance, closestAngle = getMinProxApproachAngle((await robot.get_ir_proximity()).sensors)
        pos = await robot.get_position()
        robotPos = (pos.x,pos.y)
        if checkPositionArrived(robotPos, DESTINATION, ARRIVAL_THRESHOLD):
            HAS_ARRIVED = True
            await robot.set_wheel_speeds(0,0)
            await robot.set_lights_spin_rgb(0, 255, 0)
            await robot.play_note(Note.G4, 0.5)
            await robot.play_note(Note.G4, 0.5)
            await robot.play_note(Note.A3, 0.5)
            await robot.play_note(Note.G4, 0.5)
            return
        if BUTTON_TOUCHED:
            await robot.set_wheel_speeds(0,0)
            await robot.set_lights_rgb(255,0,0)
    if closestDistance <= 20:
        await robot.set_wheel_speeds(0,0)
        HAS_FOUND_OBSTACLE = True
    if closestAngle > 0:
        await robot.turn_left(90-closestAngle)
        SENSOR2CHECK = 6
    elif closestAngle < -3:
        await robot.turn_right(90 - abs(closestAngle))
        SENSOR2CHECK = 0
    elif closestAngle == -3:
        await robot.turn_right(90)
        SENSOR2CHECK = 0
    # for index, angle in enumerate(IR_ANGLES):
    #     if closestAngle == angle:
    #         SENSOR2CHECK = index
    #         break
    HAS_REALIGNED = False
    await followObstacle(robot)
    



# === FOLLOW OBSTACLE
async def followObstacle(robot):
    global SENSOR2CHECK
    global BUTTON_TOUCHED
    readings = (await robot.get_ir_proximity()).sensors
    checkProximity = 4095/(readings[SENSOR2CHECK] + 1)
    await robot.set_wheel_speeds(10,10)
    while checkProximity < 100:
        readings = (await robot.get_ir_proximity()).sensors
        checkProximity = 4095/(readings[SENSOR2CHECK] + 1)
        if checkProximity < 20 and SENSOR2CHECK == 6:
            await robot.turn_left(3)
        elif checkProximity < 20 and SENSOR2CHECK == 0:
            await robot.turn_right(3)
        else:
            await robot.set_wheel_speeds(10,10)
                    
        if BUTTON_TOUCHED:
            await robot.set_wheel_speeds(0,0)
            await robot.set_lights_rgb(255,0,0)

    if checkProximity >= 100:
        await robot.set_wheel_speeds(0,0)
        await robot.move(15)
        await realignRobot(robot)
    
        
# ==========================================================

# Main function

@event(robot.when_play)
async def makeDelivery(robot):
    global BUTTON_TOUCHED, HAS_COLLIDED, HAS_REALIGNED, HAS_FOUND_OBSTACLE
    global SENSOR2CHECK, HAS_ARRIVED, DESTINATION, ARRIVAL_THRESHOLD, IR_ANGLES
    while not BUTTON_TOUCHED and not HAS_ARRIVED:
        pos = await robot.get_position()
        robotPos = (pos.x,pos.y)
        if checkPositionArrived(robotPos, DESTINATION, ARRIVAL_THRESHOLD):
            await robot.set_wheel_speeds(0,0)
            await robot.set_lights_spin_rgb(0, 255, 0)
            await robot.play_note(Note.G4, 0.5)
            await robot.play_note(Note.G4, 0.5)
            await robot.play_note(Note.A3, 0.5)
            await robot.play_note(Note.G4, 0.5)
        else:
            if not HAS_REALIGNED:
                await realignRobot(robot)
                HAS_REALIGNED = True
            if not HAS_FOUND_OBSTACLE:
                await moveTowardGoal(robot)
        if BUTTON_TOUCHED:
            await robot.set_wheel_speeds(0,0)
            await robot.set_lights_rgb(255,0,0)

# start the robot
robot.play()
