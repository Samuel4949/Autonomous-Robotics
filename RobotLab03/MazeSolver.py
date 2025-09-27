from irobot_edu_sdk.backend.bluetooth import Bluetooth
from irobot_edu_sdk.robots import event, hand_over, Color, Robot, Root, Create3
from irobot_edu_sdk.music import Note
from collections import deque

# robot is the instance of the robot that will allow us to call its methods and to define events with the @event decorator.
robot = Create3(Bluetooth("MARIA-BOT"))  # Will connect to the first robot found.

# === FLAG VARIABLES
BUTTON_TOUCHED = False
HAS_ARRIVED = False

# === MAZE DICTIONARY
N_X_CELLS = 3 # Size of maze (x dimension)
N_Y_CELLS = 3 # Size of maze (y dimension)
CELL_DIM = 50


# === DEFINING ORIGIN AND DESTINATION
PREV_CELL = None
START = (0,0)
CURR_CELL = START
DESTINATION = (2,2)


# === PROXIMITY TOLERANCES
WALL_THRESHOLD = 80

# ==========================================================
# FAIL SAFE MECHANISMS

# EITHER BUTTON
@event(robot.when_touched, [True, True])  # User buttons: [(.), (..)]
async def when_either_button_touched(robot):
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

# ==========================================================
# Helper Functions

def createMazeDict(nXCells, nYCells, cellDim):
    mazeDict = {}
    for xCells in range(nXCells):
        for yCells in range(nYCells):
            mazeDict[(xCells, yCells)] = {"position": (cellDim*xCells, cellDim*yCells), "neighbors": [], "visited": False, "cost": 0}
    return mazeDict
    
def addAllNeighbors(mazeDict, nXcells, nYCells):
    for key, value in mazeDict.items():
        if key[0] -1 >= 0:
            value["neighbors"].append((key[0] - 1, key[1]))
        if key[1]+ 1 <= nYCells - 1:
            value["neighbors"].append((key[0], key[1] +1))
        if key[0] +1 <= nXcells - 1:
            value["neighbors"].append((key[0] +1, key[1]))
        if key[1] -1 >= 0:
            value["neighbors"].append((key[0], key[1] -1))
    return mazeDict
            
    
def getRobotOrientation(heading):
    if heading < 135 and heading > 45:
        return "N"
    if heading > 135 and heading < 225:
        return "W"
    if heading > 225 and heading < 315:
        return "S"
    if heading > 315 or heading < 45:
        return "E"


def getPotentialNeighbors(currentCell,orientation):
    x,y = currentCell
    if orientation == "N":
        frontCell = x, y+1
        leftCell = x-1, y
        rightCell = x+1,y
        backCell = x, y-1
    if orientation == "W":
        frontCell = x-1, y
        leftCell = x, y-1
        rightCell = x,y+1
        backCell = x+1, y
    if orientation == "E":
        frontCell = x+1, y
        leftCell = x, y+1
        rightCell = x,y-1
        backCell = x-1, y
    if orientation == "S":
        frontCell = x, y-1
        leftCell = x+1, y
        rightCell = x-1,y
        backCell = x, y+1
    listCords = [leftCell,frontCell,rightCell,backCell]
    return listCords
       
def isValidCell(cellIndices,nXCells,nYCells):
    x,y = cellIndices
    if x > 0 and x < nXCells and y > 0 and y < nYCells:
        return True
    else:
        return False  

def getWallConfiguration(IR0,IR3,IR6,threshold):
    wallsDetected = []
    prox1 = 4095/(IR0+1)
    prox2 = 4095/(IR3+1)
    prox3 = 4095/(IR6+1)
    if prox1 <= threshold:
        wallsDetected.append(True)
    else:
        wallsDetected.append(False)
    if prox2 <= threshold:
        wallsDetected.append(True)
    else:
        wallsDetected.append(False)
    if prox3 <= threshold:
        wallsDetected.append(True)
    else:
        wallsDetected.append(False)
    return wallsDetected

def getNavigableNeighbors(wallsAroundCell, potentialNeighbors, prevCell, nXCells, nYCells):
    navNeighbors = []
    if prevCell != None:
        navNeighbors.append(prevCell)
    for index, cell in enumerate(potentialNeighbors[:-1]):
        if wallsAroundCell[index] == False:
            navNeighbors.append(cell)
    return navNeighbors

def updateMazeNeighbors(mazeDict, currentCell, navNeighbors):
    for key, value in mazeDict.items():
        if currentCell in value["neighbors"] and key not in navNeighbors:
            value["neighbors"].remove(currentCell)
    mazeDict[currentCell]["neighbors"] = navNeighbors
    return mazeDict

def getNextCell(mazeDict,currentCell):
    lowestCost = 10000
    nextcell = ()
    neighbors = mazeDict[currentCell]["neighbors"]
    for neighbor in neighbors:
        if mazeDict[neighbor]["visited"] == False:
            if mazeDict[neighbor]["cost"] < lowestCost:
                lowestCost = mazeDict[neighbor]["cost"]
                nextcell = neighbor
    if nextcell == ():
        for neighbor in neighbors:
            if mazeDict[neighbor]["cost"] < lowestCost:
                lowestCost = mazeDict[neighbor]["cost"]
                nextcell = neighbor
    return nextcell

def checkCellArrived(currentCell,destination):
    if currentCell == destination:
        return True
    else:
        return False

def printMazeGrid(mazeDict, nXCells, nYCells, attribute):
    for y in range(nYCells - 1, -1, -1):
        row = '| '
        for x in range(nXCells):
            cell_value = mazeDict[(x, y)][attribute]
            row += '{} | '.format(cell_value)
        print(row[:-1])

def updateMazeCost(mazeDict, start, goal):
    for (i,j) in mazeDict.keys():
        mazeDict[(i,j)]["flooded"] = False

    queue = deque([goal])
    mazeDict[goal]['cost'] = 0
    mazeDict[goal]['flooded'] = True

    while queue:
        current = queue.popleft()
        current_cost = mazeDict[current]['cost']

        for neighbor in mazeDict[current]['neighbors']:
            if not mazeDict[neighbor]['flooded']:
                mazeDict[neighbor]['flooded'] = True
                mazeDict[neighbor]['cost'] = current_cost + 1
                queue.append(neighbor)

    return mazeDict

# === BUILD MAZE DICTIONARY

MAZE_DICT = createMazeDict(N_X_CELLS, N_Y_CELLS, CELL_DIM)
MAZE_DICT = addAllNeighbors(MAZE_DICT, N_X_CELLS, N_Y_CELLS)
MAZE_DICT[CURR_CELL]["visited"] = True

# ==========================================================
# EXPLORATION AND NAVIGATION

# === EXPLORE MAZE
async def navigateToNextCell(robot, nextCell, orientation):
    global MAZE_DICT, PREV_CELL, CURR_CELL, CELL_DIM
    xCell,yCell = CURR_CELL
    nxCell, yxCell = nextCell
    xpos, ypos = (nxCell - xCell), (yxCell - yCell)
    if xpos == 0:
        pass
    elif xpos == 1:
        if orientation == "N":
            await robot.turn_right(90)
        elif orientation == "E":
            pass
        elif orientation == "S":
            await robot.turn_left(90)
        else:
            await robot.turn_right(180)
    elif xpos == -1:
        if orientation == "N":
            await robot.turn_left(90)
        elif orientation == "E":
            await robot.turn_right(180)
        elif orientation == "S":
            await robot.turn_right(90)
        else:
            pass
    if ypos == 1:
        if orientation == "N":
            pass
        elif orientation == "E":
            await robot.turn_left(90)
        elif orientation == "S":
            await robot.turn_right(180)
        else:
            await robot.turn_right(180)
    elif ypos == -1:
        if orientation == "N":
            await robot.turn_left(180)
        elif orientation == "E":
            await robot.turn_right(90)
        elif orientation == "S":
            pass
        else:
            await robot.turn_left(90)
    
    if BUTTON_TOUCHED:
        await robot.set_wheel_speeds(0,0)
        await robot.set_lights_rgb(255,0,0)
        return

    await robot.move(CELL_DIM)
    
    MAZE_DICT[CURR_CELL]["visited"] = True
    PREV_CELL = CURR_CELL
    CURR_CELL = nextCell
    
    
    

@event(robot.when_play)
async def navigateMaze(robot):
    global BUTTON_TOUCHED, HAS_ARRIVED
    global PREV_CELL, CURR_CELL, START, DESTINATION
    global MAZE_DICT, N_X_CELLS, N_Y_CELLS, CELL_DIM, WALL_THRESHOLD
    while not BUTTON_TOUCHED and not HAS_ARRIVED:
        pos = await robot.get_position()
        readings = (await robot.get_ir_proximity()).sensors
        IR0, IR3, IR6 = readings[0], readings[3], readings[6]
        if checkCellArrived(CURR_CELL, DESTINATION):
            await robot.set_wheel_speeds(0,0)
            await robot.set_lights_spin_rgb(0, 255, 0)
            HAS_ARRIVED = True
        
        if BUTTON_TOUCHED:
            await robot.set_wheel_speeds(0,0)
            await robot.set_lights_rgb(255,0,0)
        
        if HAS_ARRIVED:
            await robot.set_wheel_speeds(0,0)
            await robot.set_lights_spin_rgb(0, 255, 0)
            return
        
        orientation = getRobotOrientation(pos.heading)
        pNeighbors = getPotentialNeighbors(CURR_CELL, orientation)
        walls = getWallConfiguration(IR0, IR3, IR6, WALL_THRESHOLD)
        
        navNeighbors = getNavigableNeighbors(walls,pNeighbors, PREV_CELL, N_X_CELLS, N_Y_CELLS)
        MAZE_DICT = updateMazeNeighbors(MAZE_DICT, CURR_CELL, navNeighbors)
        MAZE_DICT = updateMazeCost(MAZE_DICT, START, DESTINATION)
        nextCell = getNextCell(MAZE_DICT, CURR_CELL)
        await navigateToNextCell(robot, nextCell, orientation)
    

robot.play()
