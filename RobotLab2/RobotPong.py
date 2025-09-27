from irobot_edu_sdk.backend.bluetooth import Bluetooth
from irobot_edu_sdk.robots import event, hand_over, Color, Robot, Root, Create3
from irobot_edu_sdk.music import Note

robot = Create3(Bluetooth("COLLIN-BOT"))   # Put robot name here.

# IR Sensor Angles
IR_ANGLES = [-65.3, -38.0, -20.0, -3.0, 14.25, 34.0, 65.3]
BUTTON_TOUCHED = False
CYAN = True
# --------------------------------------------------------
# Implement the first two functions so that the robot
# will stop and turn on a solid red light
# when any button or bumper is pressed.
# --------------------------------------------------------

# EITHER BUTTON
@event(robot.when_touched, [True, True])  # User buttons: [(.), (..)]
async def when_either_touched(robot):
    global BUTTON_TOUCHED
    await robot.set_wheel_speeds(0,0)
    await robot.set_lights_rgb(255,0,0)
    BUTTON_TOUCHED = True
    

# EITHER BUMPER
@event(robot.when_bumped, [True, True])  # [left, right]
async def when_either_bumped(robot):
    global BUTTON_TOUCHED
    await robot.set_wheel_speeds(0,0)
    await robot.set_lights_rgb(255,0,0)
    BUTTON_TOUCHED = True

# --------------------------------------------------------
# Implement robotPong() so that the robot:
#     Sets the initial light to cyan.
#     Moves in a straight line at 15 units/s.
#     CONTINUOUSLY checks IR readings for nearby walls.
#     If the closest wall is <= 20 units away,
#         Momentarily stop.
#         Reflect its direction based on the angle of the wall.
#         Change the light from cyan to magenta, or vice versa.
# --------------------------------------------------------

@event(robot.when_play)
async def robotPong(robot):
    """
    Use the following two lines somewhere in your code to calculate the
    angle and direction of reflection from a list of IR readings:
        (approx_dist, approx_angle) = angleOfClosestWall(ir_readings)
        (direction, turningAngle) = calculateReflectionAngle(approx_angle)
    Then, if the closest wall is less than 20 cm away, use the
    direction and the turningAngle to determine how to rotate the robot to
    reflect.
    """
    
    global CYAN
    count = 0
    await robot.set_lights_rgb(0,255,255)
    while not BUTTON_TOUCHED:
        await robot.set_wheel_speeds(15,15)
        ir_readings = (await robot.get_ir_proximity()).sensors
        (approx_dist, approx_angle) = angleOfClosestWall(ir_readings)
        
        if approx_dist <= 20:
            await robot.set_wheel_speeds(0,0)
            (direction, turningAngle) = calculateReflectionAngle(approx_angle)
            if CYAN == True:
                CYAN = False
                if direction == "right":
                    await robot.turn_right(turningAngle)
                else:
                    await robot.turn_left(turningAngle)
                await robot.set_lights_rgb(255,0,255)
                count += 1
            else:
                CYAN = True
                if direction == "right":
                    await robot.turn_right(turningAngle)
                else:
                    await robot.turn_left(turningAngle)
                await robot.set_lights_rgb(0,255,255)
                count += 1
            if count == 7:
                count = 0
            if count == 0:
                await robot.play_note(Note.C5, 0.5)
            elif count == 1:
                await robot.play_note(Note.D5, 0.5)
            elif count == 2:
                await robot.play_note(Note.E5, 0.5)
            elif count == 3:
                await robot.play_note(Note.F5, 0.5)
            elif count == 4:
                await robot.play_note(Note.G5, 0.5)
            elif count == 5:
                await robot.play_note(Note.A5, 0.5)
            elif count == 6:
                await robot.play_note(Note.B5, 0.5)
        await robot.set_wheel_speeds(15,15)
    if BUTTON_TOUCHED:
        await robot.set_wheel_speeds(0,0)


def angleOfClosestWall(readings):
    """Remember that this function can be autograded!"""
    IR_ANGLES = [-65.3, -38.0, -20.0, -3.0, 14.25, 34.0, 65.3]
    closestProx = 1000000000
    closeIndex = 0
    for index, reading in enumerate(readings):
        proximity = 4095/(reading + 1)
        if proximity < closestProx:
            closestProx = proximity
            closeIndex = index
    return round(closestProx,3), IR_ANGLES[closeIndex]
                

def calculateReflectionAngle(angle):
    """Remember that this function can be autograded!"""
    if angle < 0:
        return("right",round(180+(2*angle),3))
    else:
        return("left",round(180-(2*angle),3))

# start the robot
robot.play()
