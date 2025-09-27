from irobot_edu_sdk.backend.bluetooth import Bluetooth
from irobot_edu_sdk.robots import event, hand_over, Color, Robot, Root, Create3
from irobot_edu_sdk.music import Note
import math as m

robot = Create3(Bluetooth("COLLIN-BOT"))   # Put robot name here.

# --------------------------------------------------------
# Global Variables - feel free to add your own as necessary
# --------------------------------------------------------

# Behavorial
HAS_COLLIDED = False     # The robot has collided with a wall.
HAS_EXPLORED = False     # The robot has finished exploring the box.
HAS_SWEPT = False        # The robot has finished sweeping, and
                         # has arrived at its final destination.

# Spatial Awareness
SENSOR2CHECK = 0         # The index of the sensor that corresponds 
                         # with the closest side wall,
                         # either 0 for left-most or -1 for right-most.
ROTATION_DIR = 0         # The direction the robot needs to explore.
CORNERS = []             # A list that stores all the corners as the robot explores.
DESTINATION = ()         # The point that is the farthest away from the robot.
                         # This point becomes the robot's final destination.

# Constants - Do not change.
ARRIVAL_THRESHOLD = 5    # We say that the robot has arrived at its final
                         # destination if the distance between the robot's
                         # position and the location of the final destination
                         # is less than or equal to this value.
SPEED = 10               # The speed at which the robot should normally move.
ROBOT_MOVE_DISTANCE = 15 # The distance by which the robot needs to move 
                         # to the side to sweep a new column of the box.
                         
BUTTON_TOUCHED = False

# --------------------------------------------------------
# Implement these three helper functions so that they
# can be used later on.
# --------------------------------------------------------

# Helper Function 1
def farthestDistance(aTup, tupList):
    farthest = -10000
   
    for pos in tupList:
        distance = m.sqrt((pos[0] - aTup[0])**2 + (pos[1] - aTup[1])**2)
        if distance > farthest:
            farthest = distance
            farthestPos = pos
    return farthestPos

def movementDirection(readings):
    for reading in range(len(readings)):
        if (readings[0]+readings[1]+readings[2]) > (readings[4]+readings[5]+readings[6]):
            return 'clockwise'
        else:
            return 'counterclockwise'

def checkPositionArrived(current_position, destination, threshold):
    distance = m.sqrt((destination[0] - current_position[0])**2 + (destination[1] - current_position[1])**2)
    if distance <= threshold:
        return True
    else:
        return False
# --------------------------------------------------------
# Implement the these two functions so that the robot
# will stop and turn on a solid red light
# when any button or bumper is pressed.
# --------------------------------------------------------

# EITHER BUTTON
@event(robot.when_touched, [True, True])  # User buttons: [(.), (..)]
async def when_either_button_touched(robot):
    await robot.set_wheel_speeds(0,0)
    await robot.set_lights_rgb(255,0,0)
    global BUTTON_TOUCHED
    BUTTON_TOUCHED = True
    
# EITHER BUMPER
@event(robot.when_bumped, [True, True])  # [left, right]
async def when_either_bumped(robot):
    await robot.set_wheel_speeds(0,0)
    await robot.set_lights_rgb(255,0,0)
    global BUTTON_TOUCHED
    BUTTON_TOUCHED = True

# --------------------------------------------------------
# Implement play such that the robot:
#     Resets its navigational coordinate system.
#     Uses movementDirection() to determine which direction
#         the robot should plan to explore the box.
#     Sets SENSOR2CHECK and ROTATION_DIR depending on whether
#         the robot is going to move clockwise or counterclockwise.
#     Sets the wheel speed to SPEED
#     Calls sweep() and explore() inside of a while loop.
#         If the robot has not finished exploring, call explore()
#         If the robot has finished exploring, call sweep()
#     Stops execution after a collision or after the final
#         destination is reached.
# --------------------------------------------------------

@event(robot.when_play)
async def play(robot):
    global HAS_COLLIDED, HAS_EXPLORED, HAS_SWEPT, SENSOR2CHECK
    global ROTATION_DIR, CORNERS, DESTINATION, ARRIVAL_THRESHOLD
    global SPEED, ROBOT_MOVE_DISTANCE
    await robot.reset_navigation()
    readings = (await robot.get_ir_proximity()).sensors
    ROTATION_DIR = movementDirection(readings)
    if HAS_EXPLORED == False:
        if ROTATION_DIR == 'clockwise':
            SENSOR2CHECK = 0
        elif ROTATION_DIR == 'counterclockwise':
            SENSOR2CHECK = 6
        await robot.set_wheel_speeds(SPEED,SPEED)
    while not HAS_EXPLORED and not BUTTON_TOUCHED:
        await robot.set_lights_rgb(255, 255, 237)
        await explore(robot)
    while not HAS_SWEPT and not BUTTON_TOUCHED:
        await robot.set_lights_rgb(255, 255, 0)
        await sweep(robot)


# --------------------------------------------------------
# Implement explore such that the robot:
#     Finds the front and side proximity to a wall.
#     If there is a wall within 10 units in front,
#         stop, turn 90 degrees, and continue.
#     When all four corners have been found, determine
#         the furthest corner from the robot with farthestDistance() 
#     Auto-aligns with the side boundary if the robot drifts
#         away from the side wall.
# --------------------------------------------------------

async def explore(robot):
    global HAS_COLLIDED, HAS_EXPLORED, HAS_SWEPT, SENSOR2CHECK
    global ROTATION_DIR, CORNERS, DESTINATION, ARRIVAL_THRESHOLD
    global SPEED, ROBOT_MOVE_DISTANCE
    
    # Get sensor readings
    readings = (await robot.get_ir_proximity()).sensors # a list   # get the IR raw proximity readings from the robot's sensors.
    centerReading, leftReading, rightReading = readings[3], readings[0], readings[6]
    frontProximity, leftProximity, rightProximity = 4095/(centerReading + 1), 4095/(leftReading + 1), 4095/(rightReading + 1)
        
    # Determine which sensor to use/self adjusting angles
    if ROTATION_DIR == "clockwise":
        if leftProximity >=  10:
            await robot.turn_left(3)
        elif leftProximity < 5:
            await robot.turn_right(3)   
    elif ROTATION_DIR == "counter-clockwise":
        if rightProximity >=  10:
            await robot.turn_right(3)
        elif rightProximity < 5:
            await robot.turn_left(3)

    # Prevents collision and adds corner position
    if frontProximity <= 10:
        await robot.set_wheel_speeds(0,0)
        pos = await robot.get_position()
        pos = (pos.x, pos.y)
        CORNERS.append(pos)
        if ROTATION_DIR == "clockwise":
            await robot.turn_right(90)
        else:
            await robot.turn_left(90)       
    # Moves the robot if the front proximity is larger than 10
    else:    
        await robot.set_wheel_speeds(SPEED, SPEED)
        
    # Stops the robot once it has traveled all the corners and get the farthest corner
    if len(CORNERS) == 4:
        await robot.set_wheel_speeds(0,0)
        DESTINATION = farthestDistance(pos, CORNERS)
        print(f"{DESTINATION} is the farthest corner from the robot.")
        HAS_EXPLORED = True
    
    if BUTTON_TOUCHED:
        await robot.set_wheel_speeds(0,0)
        await robot.set_lights_rgb(255,0,0)



# --------------------------------------------------------
# Implement sweep such that the robot:
#     Checks if it has reached its final destination with
#         checkPositionArrived()
#     If the robot did reach its destination, stop, set
#         lights to green, and play a happy tune.
#     Else, if the robot's front proximity to a wall is <= 10 units,
#         stop, turn 90 degrees, move forwards by ROBOT_MOVE_DISTANCE,
#         turn 90 degrees again, and start again.
# --------------------------------------------------------

async def sweep(robot): # Change tolerance for sweep and changed the baby steps
    global HAS_COLLIDED, HAS_EXPLORED, HAS_SWEPT, SENSOR2CHECK
    global ROTATION_DIR, CORNERS, DESTINATION, ARRIVAL_THRESHOLD
    global SPEED, ROBOT_MOVE_DISTANCE
    pos = await robot.get_position()
    robotPos = (pos.x,pos.y)
    readings = (await robot.get_ir_proximity()).sensors
    centerReading = readings[3]
    frontProximity = 4095/(centerReading + 1)
    if checkPositionArrived(robotPos, DESTINATION, ARRIVAL_THRESHOLD):
        await robot.set_wheel_speeds(0,0)
        await robot.set_lights_spin_rgb(0, 255, 0)
        await robot.play_note(Note.G4, 0.5)
        await robot.play_note(Note.G4, 0.5)
        await robot.play_note(Note.A3, 0.5)
        await robot.play_note(Note.G4, 0.5)
        HAS_SWEPT = True
    else:
        if frontProximity <= 10:
            if SENSOR2CHECK == 0:
                await robot.turn_right(90)
            elif SENSOR2CHECK == 6:
                await robot.turn_left(90)
            newReadings = (await robot.get_ir_proximity()).sensors
            proximity = 4095/(newReadings[3] + 1)
            if proximity < ROBOT_MOVE_DISTANCE:
                 await robot.move(proximity/3)
            else:  
                 await robot.move(ROBOT_MOVE_DISTANCE)
            if SENSOR2CHECK == 0:
                await robot.turn_right(90)
                SENSOR2CHECK = 6
            elif SENSOR2CHECK == 6:
                await robot.turn_left(90)
                SENSOR2CHECK = 0
        await robot.set_wheel_speeds(SPEED,SPEED)

    if BUTTON_TOUCHED:
        await robot.set_wheel_speeds(0,0)
        await robot.set_lights_rgb(255,0,0)

# start the robot
robot.play()
