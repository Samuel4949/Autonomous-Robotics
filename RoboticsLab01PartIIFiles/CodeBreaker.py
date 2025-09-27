from irobot_edu_sdk.backend.bluetooth import Bluetooth
from irobot_edu_sdk.robots import event, hand_over, Color, Robot, Root, Create3
from irobot_edu_sdk.music import Note

# robot is the instance of the robot that will allow us to call
# its methods and to define events with the @event decorator.
robot = Create3(Bluetooth("JOSH-BOT"))

CORRECT_CODE = "1234"
CURRENT_PWD = ""

# LEFT BUTTON
@event(robot.when_touched, [True, False])  # User buttons: [(.), (..)]
async def when_left_button_touched(robot):
    global CURRENT_PWD
    print("Left button touched")
    CURRENT_PWD += "1"
    await robot.play_note(Note.C5, 0.5)
    await checkUserCode(robot)

# RIGHT BUTTON
@event(robot.when_touched, [False, True])  # User buttons: [(.), (..)]
async def when_right_button_touched(robot):
    global CURRENT_PWD
    print("Right button touched")
    CURRENT_PWD += "2"
    await robot.play_note(Note.D5, 0.5)
    await checkUserCode(robot)



# LEFT BUMP
@event(robot.when_bumped, [True, False])  # [left, right]
async def when_left_bumped(robot):
    global CURRENT_PWD
    print("Left bumper pressed")
    CURRENT_PWD += "3"
    await robot.play_note(Note.E5, 0.5)
    await checkUserCode(robot)


# RIGHT BUMP
@event(robot.when_bumped, [False, True]) # [left, right]
async def when_right_bumped(robot):
    global CURRENT_PWD
    print("Right bumper pressed")
    CURRENT_PWD += "4"
    await robot.play_note(Note.F5, 0.5)
    await checkUserCode(robot)


async def checkUserCode(robot):
    SPEED = 6
    global CURRENT_PWD
    if len(CURRENT_PWD) != len(CORRECT_CODE):
        pass
    if len(CURRENT_PWD) == len(CORRECT_CODE):
        if CURRENT_PWD == CORRECT_CODE:
            await robot.set_wheel_speeds(SPEED, -SPEED)
            await robot.set_lights_rgb(0, 255, 0)
            await robot.play_note(Note.C1, 1)
            await robot.play_note(Note.C1, 1)
            await robot.set_lights_rgb(255,255,0)
            await robot.play_note(Note.G5, 1)
            await robot.set_wheel_speeds(-SPEED, SPEED)
            await robot.play_note(Note.G5, 1)
            await robot.play_note(Note.A5, 1)
            await robot.set_lights_rgb(255,0,255)
            await robot.play_note(Note.A5, 1)
            await robot.play_note(Note.G5, 1)
            await robot.set_wheel_speeds(0, 0)
        elif CURRENT_PWD != CORRECT_CODE:
            await robot.set_lights_rgb(255, 0, 0)
            await robot.play_note(Note.F4, 1)
            CURRENT_PWD = ""

@event(robot.when_play)
async def play(robot):
    await robot.set_lights_rgb(0, 0, 255)

robot.play()