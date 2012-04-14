import random

class space():
 
  def __init__(self, ai):
    self.ai         = ai
    self.locations  = dict()
    self.shipTypes   = self.ai.shipTypes
    self.players    = self.ai.players
    self.ships      = self.ai.ships
    '''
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
     '''
  #populates board representation
  def populate(self):
    for ship in self.ships:
      self.locations[(ship.x, ship.y)] = ship

  #returns all the valid moves of each piece
  def getStrategy(self):
    #Find each player's warp gate
    for ship in self.ships:
      #if this ship is of type Warp Gate
      if ship.type == "Warp Gate":
        #if you own this ship
        if ship.owner == self.ai.playerID:
          myGate = ship
        else:
          theirGate = ship

    for shipType in self.shipTypes:
      if shipType == 'Support' and shipType.cost <= self.ai.players[self.ai.playerID].energy:
        shipType.warpIn(myGate.x,myGate.y)
    
    #Warp in some ships
    for shipType in self.shipTypes:
      if shipType.cost <= self.players[self.ai.playerID].energy:
        shipType.warpIn(myGate.x,myGate.y)

    self.populate()
       
    enemyShips = []
    ourShips   = [] 

    for loc in self.locations:
      current = self.locations[loc]
      if self.isShipMine(current):
        ourShips.append(current)
      else:
        enemyShips.append(current)

    #Command your ships
    for ship in ourShips:  
      if enemyShips:             
        shipToAttack = random.choice(enemyShips)
      else:
        shipToAttack = theirGate

      if ship.movementLeft > 0 and ship.attacksLeft > 0:
        x, y = self.ai.pointOnLine(ship.x, ship.y, shipToAttack.x, shipToAttack.y, ship.movementLeft)
        if ship.x != x or ship.y != y:
          ship.move(x, y)

        if self.ai.distance(ship.x, ship.y, shipToAttack.x, shipToAttack.y) <= ship.range + shipToAttack.radius:
          if shipToAttack.health > 0:
            ship.attack(shipToAttack)


  def isShipMine(self, ship):
    return(ship.getOwner() == self.ai.playerID)

