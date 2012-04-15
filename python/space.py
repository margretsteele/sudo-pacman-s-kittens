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
    self.ourMines   = dict()
    self.enemyShips = dict()
    self.enemyMines = dict()
    self.shipTypes  = self.ai.shipTypes
    self.players    = self.ai.players
    self.ships      = self.ai.ships
    
    self.moveGen    = { 'EMP'              : self.mineLayerLogic,
                        'Warp Gate'        : self.warpGateLogic,
                        'Battleship'       : self.attackShipLogic,
                        'Bomber'           : self.attackShipLogic,
                        'Cruiser'          : self.attackShipLogic,
                        'Interceptor'      : self.attackShipLogic, 
                        'Juggernaut'       : self.attackShipLogic,
                        'Mine Layer'       : self.mineLayerLogic,
                        'Mine'             : self.mineLogic,
                        'Stealth'          : self.attackShipLogic,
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
      if self.isShipMine(ship) and ship.getType() != "Mine":
        self.ourShips[ship.id] = ship
      elif self.isShipMine(ship) and ship.getType() == "Mine":
        self.ourMines[ship.id] = ship
      elif ship.getType() != "Mine":
        self.enemyShips[ship.id] = ship
      else:
        self.enemyMines[ship.id] = ship

  #returns all the valid moves of each piece
  def getStrategy(self):

    avail_types = []
    for shipt in self.shipTypes:
      avail_types.append(shipt.type)

    if "Mine Layer" in avail_types and "EMP" in avail_types:
      ship_preferences = ["Stealth", "EMP", "Mine Layer", "Weapons Platform", "Battleship", "Support", "Bomber", "Cruiser", "Juggernaut", "Intercepter" ]
      ship_limit  = { key:value for key, value in zip(ship_preferences, [1, 3, 18, 2, 1, 2, 18, 2, 2, 18]) }
    elif "Juggernaut" not in avail_types and "Cruiser" not in avail_types and ("Bomber" in avail_types or "Intercepter" in avail_types):
      ship_preferences = ["Bomber", "Stealth", "Mine Layer", "Intercepter", "Weapons Platform", "EMP", "Battleship", "Support", "Cruiser", "Juggernaut", ]
      ship_limit  = { key:value for key, value in zip(ship_preferences, [25, 10, 3, 25, 1, 1, 1, 1, 1, 1]) }
    elif "Battleship" in avail_types and "Support" in avail_types:
      ship_preferences = ["Battleship", "Support", "Bomber", "Stealth", "Mine Layer", "Intercepter", "Weapons Platform", "EMP", "Cruiser", "Juggernaut", ]
      ship_limit  = { key:value for key, value in zip(ship_preferences, [1, 3, 2, 2, 1, 0, 0, 1, 1, 1]) }
    elif "Weapons Platform" in avail_types and "Support" in avail_types:
      ship_preferences = ["Weapons Platform", "Support", "Bomber", "Stealth", "Mine Layer", "Intercepter", "Battleship", "EMP", "Cruiser", "Juggernaut", ]
      ship_limit  = { key:value for key, value in zip(ship_preferences, [2, 6, 2, 2, 1, 0, 0, 1, 1, 1]) }
      self.moveGen['Support'] = self.attackShipLogic
    else:
      ship_preferences = ["Cruiser", "Support", "Weapons Platform", "Stealth", "Battleship", "Bomber", "Juggernaut", "Intercepter", "EMP", "Mine Layer"]
      ship_limit  = { key:value for key, value in zip(ship_preferences, [3, 2, 2, 9, 1, 2, 2, 18, 4, 9]) }

    energy_spent = 0
    ships_owned = { key:value for key, value in zip(ship_preferences, [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]) }
    
    #Warp in some ships
    for pref in ship_preferences:
      for shipType in self.shipTypes:
        if shipType.type == pref:
          while energy_spent <= self.ai.players[self.ai.playerID].energy:
            if shipType.cost <= self.ai.players[self.ai.playerID].energy:
              if ships_owned[shipType.type] >= ship_limit[shipType.type]:
                break

              ships_owned[shipType.type] += 1
              shipType.warpIn(ourGate.x, ourGate.y)
              energy_spent += shipType.cost
            else:
              break
          break
    self.populate()

    for mine in self.ourMines:
      current = self.ourMines[mine]
      self.moveGen[current.getType()](current)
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

  def attackShipLogic(self, ship):
    target = self.acquireTarget()

    if target not in self.shipsInRange(ship):
      x,y = self.ai.pointOnLine(ship.x, ship.y, target.x, target.y, ship.movementLeft / 2)
      if ship.x != x or ship.y != y:
        ship.move(x, y)

    if target not in self.shipsInRange(ship):
      x,y = self.ai.pointOnLine(ship.x, ship.y, target.x, target.y, ship.movementLeft)
      if ship.x != x or ship.y != y:
        ship.move(x, y)

    while ship.attacksLeft > 0:
      enemyships = self.shipsInRange(ship)
      if target in enemyships:
        ship.attack(target)
      for eship in enemyships:
        if eship.type != "Warp Gate" and ship.attacksLeft > 0:
          ship.attack(eship)
      for eship in enemyships:
        if ship.attacksLeft > 0:
          ship.attack(eship)
      if not enemyships:
        break

    if ship.health <= ship.maxHealth * .1:
      self.mineLogic(ship)

    x,y = self.ai.pointOnLine(ship.x, ship.y, ourGate.x, ourGate.y, ship.movementLeft)
    if ship.x != x or ship.y != y:
      ship.move(x, y)

    enemyships = self.shipsInRange(ship)
    total_cost = 0
    total_damage = 0
    for eship in enemyships:
      total_damage += eship.damage
      if ship.selfDestructDamage >= eship.health:
        total_cost += ship.cost

    if total_damage >= ship.health or total_cost >= ship.cost * 2:
        ship.selfDestruct()

  def mineLayerLogic(self, ship):
    x,y = self.ai.pointOnLine(ship.x, ship.y, theirGate.x, theirGate.y, ship.movementLeft)
    if ship.x != x or ship.y != y:
      ship.move(x, y)

    if ship.attacksLeft > 0 and not (x, y) in self.ourMines:
      if random.choice([1, 2, 3]) == 1:
        ship.attack(theirGate)
    else:
      self.mineLogic(ship)

  def mineLogic(self, ship):
    for enemyShip in self.enemyShips:
      currentShip = self.enemyShips[enemyShip]
      if self.isEnemyShipInRange(ship, currentShip):
        ship.selfDestruct()
        break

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
      ship.attack(self.acquireTarget())
      return
      for target in enemyships:
        if target.type == "Weapons Platform":
          if ship.attacksLeft > 0:
            ship.attack(target)
            break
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
    return(self.ai.distance(ship.x, ship.y, enemyShip.x, enemyShip.y) <= ship.range)

  def isShipMine(self, ship):
    return(ship.getOwner() == self.ai.playerID)

  def shipsInRange(self, ship):
    ships = []
    for current in self.enemyShips:
      enemyShip = self.enemyShips[current]
      if self.isEnemyShipInRange(ship, enemyShip):
        ships.append(enemyShip)

    ships.sort(reverse=False, key=lambda x: x.health)
    
    return ships

  def acquireTarget(self):
    if len(self.enemyShips) > len(self.ourShips):
      best_val = 10000
    else:
      best_val = -1000

    for current in self.enemyShips:
      enemyShip = self.enemyShips[current]

      if len(self.enemyShips) > len(self.ourShips):
        if self.ai.distance(ourGate.x, ourGate.y, enemyShip.x, enemyShip.y) < best_val:
          best_val = self.ai.distance(ourGate.x, ourGate.y, enemyShip.x, enemyShip.y)
          best_target = enemyShip
      else:
        if enemyShip.cost > best_val:
          best_val = enemyShip.cost
          best_target = enemyShip

    return best_target












