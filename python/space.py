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
    self.enemyMines = dict()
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
      elif ship.getType() != "Mine":
        self.enemyShips[(ship.x, ship.y)] = ship
      else:
        self.enemyMines[(ship.x, ship.y)] = ship

  #returns all the valid moves of each piece
  def getStrategy(self):
    ship_preferences = ["Battleship", "Support", "Weapons Platform", "Mine Layer", "Cruiser", "Stealth", "Bomber", "Juggernaut", "Intercepter", "EMP"]

    energy_spent = 0
    ships_owned = { key:value for key, value in zip(ship_preferences, [0, 0, 0, 0, 0, 0, 0, 0]) }
    ship_limit  = { key:value for key, value in zip(ship_preferences, [1, 2, 1, 2, 5, 9, 9, 9]) }

    #Warp in some ships
    for pref in ship_preferences:
      for shipType in self.shipTypes:
        if shipType.type == pref:
          while energy_spent < self.ai.players[self.ai.playerID].energy:
            if shipType.cost <= self.ai.players[self.ai.playerID].energy:
              if shipType.type == "Battleship" and ships_owned["Battleship"] > 0:
                break
              if shipType.type == "Support" and ships_owned["Support"] > 1:
                break
              if shipType.type == "EMP" and ships_owned["EMP"] > 0:
                break
              if shipType.type == "Mine Layer" and ships_owned["Mine Layer"] > 1:
                break
              if shipType.type == "Weapons Platform" and ships_owned["Weapons Platform"] > 0:
                break

              ships_owned[shipType.type] += 1
              shipType.warpIn(ourGate.x, ourGate.y)
              energy_spent += shipType.cost
            else:
              break

    self.populate()

    for ship in self.ourShips:
      current = self.ourShips[ship]
      self.moveGen[current.getType()](current)

  def empLogic(self, ship):
    x,y = self.ai.pointOnLine(ship.x, ship.y, ourGate.x, ourGate.y, ship.movementLeft)
    if ship.x != x or ship.y != y:
      ship.move(x, y)    
    if self.ai.turnNumber > 5 and ship.attacksLeft > 0:
      ship.attack(ourGate)
    elif self.ai.turnNumber > 5 and ship.attacksLeft == 0:
      x,y = self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft)
      if ship.x != x or ship.y != y:
        ship.move(x, y)
      self.mineLogic(ship)

  def warpGateLogic(self, ship):
    x,y = self.ai.pointOnLine(ship.x, ship.y, 0, -410, ship.movementLeft)
    if ship.x != x or ship.y != y:
      ship.move(x, y)

  def battleshipLogic(self, ship):
    x,y = self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft)
    if ship.x != x or ship.y != y:
      ship.move(x, y)
    if ship.attacksLeft > 0:
      enemyships = self.shipsInRange(ship)
      for target in enemyships:
        if target.type != "Warp Gate":
          ship.attack(target)
          break
      for target in enemyships:
        if ship.attacksLeft > 0:
          ship.attack(target)

  def bomberLogic(self, ship):
    x,y = self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft)
    if ship.x != x or ship.y != y:
      ship.move(x, y)
    if ship.attacksLeft > 0:
      enemyships = self.shipsInRange(ship)
      for target in enemyships:
        if target.type != "Warp Gate":
          ship.attack(target)
          break
      for target in enemyships:
        if ship.attacksLeft > 0:
          ship.attack(target)

  def cruiserLogic(self, ship):
    x,y = self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft)
    if ship.x != x or ship.y != y:
      ship.move(x, y)
    if ship.attacksLeft > 0:
      enemyships = self.shipsInRange(ship)
      for target in enemyships:
        if target.type != "Warp Gate":
          ship.attack(target)
          break
      for target in enemyships:
        if ship.attacksLeft > 0:
          ship.attack(target)

  def interceptorLogic(self, ship):
    x,y = self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft)
    if ship.x != x or ship.y != y:
      ship.move(x, y)
    if ship.attacksLeft > 0:
      enemyships = self.shipsInRange(ship)
      for target in enemyships:
        if target.type != "Warp Gate":
          ship.attack(target)
          break
      for target in enemyships:
        if ship.attacksLeft > 0:
          ship.attack(target)

  def juggernautLogic(self, ship):
    x,y = self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft)
    if ship.x != x or ship.y != y:
      ship.move(x, y)
    if ship.attacksLeft > 0:
      enemyships = self.shipsInRange(ship)
      for target in enemyships:
        if target.type != "Warp Gate":
          ship.attack(target)
          break
      for target in enemyships:
        if ship.attacksLeft > 0:
          ship.attack(target)

  def mineLayerLogic(self, ship):
    x,y = self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft)
    if ship.x != x or ship.y != y:
      ship.move(x, y)
    if ship.attacksLeft > 0:
      if random.choice([1, 2]) == 1:
        ship.attack(theirGate)
    else:
      x,y = self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft)
      if ship.x != x or ship.y != y:
        ship.move(x, y)
      self.mineLogic(ship)

  def mineLogic(self, ship):
    for enemyShip in self.enemyShips:
      currentShip = self.enemyShips[enemyShip]
      if self.isEnemyShipInRange(ship, currentShip):
        ship.selfDestruct()
        break

  def stealthLogic(self, ship):
    x,y = self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft)
    if ship.x != x or ship.y != y:
      ship.move(x, y)
    if ship.attacksLeft > 0:
      enemyships = self.shipsInRange(ship)
      for target in enemyships:
        if target.type != "Warp Gate":
          if ship.attacksLeft > 0:
            ship.attack(target)
            break
      for target in enemyships:
        if ship.attacksLeft > 0:
          ship.attack(target)

  def supportLogic(self, ship):
    x,y = self.ai.pointOnLine(ship.x, ship.y, ourGate.x, ourGate.y, ship.movementLeft)
    if ship.x != x or ship.y != y:
      ship.move(x, y)

  def weaponsPlatformLogic(self, ship):
    enemyships = self.shipsInRange(ship)
    x,y = self.ai.pointOnLine(ship.x, ship.y, 0, 458, ship.movementLeft)
    if ship.x != x or ship.y != y:
      ship.move(x, y)
    if ship.attacksLeft > 0:
      for target in enemyships:
        if target.type == "Support":
          if ship.attacksLeft > 0:
            ship.attack(target)
            break
      for target in enemyships:
        if target.type == "Warp Gate":
          if ship.attacksLeft > 0:
            ship.attack(target)

  def isEnemyShipInRange(self, ship, enemyShip):
    return(self.ai.distance(ship.x, ship.y, enemyShip.x, enemyShip.y) < ship.range)

  def isShipMine(self, ship):
    return(ship.getOwner() == self.ai.playerID)

  def shipsInRange(self, ship):
    ships = []
    for current in self.enemyShips:
      enemyShip = self.enemyShips[current]
      if self.isEnemyShipInRange(ship, enemyShip):
        ships.append(enemyShip)

    ships.sort(reverse=True, key=lambda x: x.cost)
    
    return ships















