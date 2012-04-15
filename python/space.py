import random
import math

ourGate = dict()
theirGate = dict()

class space():
 
  def __init__(self, ai):
    global ourGate
    global theirGate

    self.ai         = ai
    self.ourShips   = dict()
    self.enemyShips = dict()
    self.shipTypes  = self.ai.shipTypes
    self.players    = self.ai.players
    self.ships      = self.ai.ships
    
    self.moveGen    = { 'EMP'              : self.empLogic,
                        'Warp Gate'        : self.warpGateLogic,
                        'Battleship'       : self.battleshipLogic,
                        'Bomber'           : self.bomberLogic,
                        'Cruiser'          : self.cruiserLogic,
                        'Interceptor'      : self.interceptorLogic, 
                        'Juggernaut'       : self.juggernautLogic,
                        'Mine Layer'       : self.mineLayerLogic,
                        'Mine'             : self.mineLogic,
                        'Stealth'          : self.stealthLogic,
                        'Support'          : self.supportLogic,
                        'Weapons Platform' : self.weaponsPlatformLogic    }

    #Find each player's warp gate
    for ship in self.ships:
      if ship.type == "Warp Gate":
        if ship.owner == self.ai.playerID:
          ourGate = ship
        else:
          theirGate = ship



  #populates board representation
  def populate(self):
    for ship in self.ships:
      if self.isShipMine(ship):
        self.ourShips[(ship.x, ship.y)] = ship
      else:
        self.enemyShips[(ship.x, ship.y)] = ship

  #returns all the valid moves of each piece
  def getStrategy(self):
    for shipType in self.shipTypes:
      if shipType == 'Support' and shipType.cost <= self.ai.players[self.ai.playerID].energy:
        shipType.warpIn(ourGate.x,ourGate.y)
    
    #Warp in some ships
    for shipType in self.shipTypes:
      if shipType.cost <= self.players[self.ai.playerID].energy:
        shipType.warpIn(ourGate.x,ourGate.y)

    self.populate()

    for ship in self.ourShips:
      current = self.ourShips[ship]
      self.moveGen[current.getType()](current)

  def empLogic(self, ship):
    if self.ai.turnNumber > 5 and ship.attacksLeft > 0:
      ship.attack(ourGate)
    elif self.ai.turnNumber > 5 and ship.attacksLeft == 0:
      self.mineLogic(ship)

  def warpGateLogic(self, ship):
    x,y = self.ai.pointOnLine(ship.x, ship.y, ourGate.x, -500, ship.movementLeft)
    if ship.x != x or ship.y != y:
      ship.move(x, y)

  def battleshipLogic(self, ship):
    ship.move(*self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft))
    if ship.attacksLeft > 0:
      ship.attack(theirGate)

  def bomberLogic(self, ship):
    ship.move(*self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft))
    if ship.attacksLeft > 0:
      ship.attack(theirGate)

  def cruiserLogic(self, ship):
    ship.move(*self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft))
    if ship.attacksLeft > 0:
      ship.attack(theirGate)

  def interceptorLogic(self, ship):
    ship.move(*self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft))
    if ship.attacksLeft > 0:
      ship.attack(theirGate)

  def juggernautLogic(self, ship):
    ship.move(*self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft))
    if ship.attacksLeft > 0:
      ship.attack(theirGate)

  def mineLayerLogic(self, ship):
    ship.move(*self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft))
    if ship.attacksLeft > 0:
      if random.choice([1, 2]) == 1:
        ship.attack(theirGate)
    else:
      self.mineLogic(ship)

  def mineLogic(self, ship):
    for enemyShip in self.enemyShips:
      currentShip = self.enemyShips[enemyShip]
      if self.isEnemyShipInRange(ship, currentShip):
        ship.selfDestruct()
        break

  def stealthLogic(self, ship):
    ship.move(*self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft))
    if ship.attacksLeft > 0:
      ship.attack(theirGate)

  def supportLogic(self, ship):
    ship.move(*self.ai.pointOnLine(ship.x, ship.y, ourGate.x, ourGate.y, ship.movementLeft))

  def weaponsPlatformLogic(self, ship):
    ship.move(*self.ai.pointOnLine(ship.x, ship.y, ourGate.x, 500, ship.movementLeft))
    if ship.attacksLeft > 0:
      ship.attack(theirGate)

  def isEnemyShipInRange(self, ship, enemyShip):
    return(self.ai.distance(ship.x, ship.y, enemyShip.x, enemyShip.y) < ship.range)

  def isShipMine(self, ship):
    return(ship.getOwner() == self.ai.playerID)



