#-*-python-*-
from BaseAI import BaseAI
from GameObject import *
from space import space

class AI(BaseAI):
  """The class implementing gameplay logic."""
  @staticmethod
  def username():
    return "sudo-pacman-s-kittens"

  @staticmethod
  def password():
    return "k7ttZr"

  ##This function is called once, before your first turn
  def init(self):
    pass

  ##This function is called once, after your last turn
  def end(self):
    pass

  ##This function is called each time it is your turn
  ##Return true to end your turn, return false to ask the server for updated information
  def run(self):
    s = space(self)
    s.getStrategy()
    return 1

  def __init__(self, conn):
    BaseAI.__init__(self, conn)
