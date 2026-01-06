from hand import Hand

class Dealer:
    def __init__(self):
        self.hand = Hand([])
        self.visible_card = None
        self.hidden_card = None

    def must_hit(self):
        if self.hand.value() < 17:
            return True
        # Stand on soft 17
        if self.hand.value() == 17 and self.hand.is_soft():
            return False
        return False