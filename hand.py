class Hand:
    def __init__(self, cards, bet=0):
        self.cards = cards
        self.bet = bet
        self.RANK_MAP = {
            '2': 2, '3': 3, '4': 4, '5': 5, '6': 6,
            '7': 7, '8': 8, '9': 9, '10': 10,
            'J': 10, 'Q': 10, 'K': 10, 'A': 11
        }

        self.is_active = True
        self.is_split_aces = False
        self.can_blackjack = True

        self.insurance_cost = 0
        self.is_insured = False

    def value(self):
        total = 0
        aces = 0
        for card in self.cards:
            if card.rank == 'A':
                aces += 1
                total += 11
            else:
                total += self.RANK_MAP[card.rank]

        while total > 21 and aces > 0:
            total -= 10
            aces -= 1

        return total

    def soft_value(self):
        total = 0
        aces = 0

        for card in self.cards:
            if card.rank == 'A':
                aces += 1
                total += 11
            else:
                total += self.RANK_MAP[card.rank]

        if aces > 0 and total <= 21:
            return total
        return None

    def add_card(self, card):
        self.cards.append(card)

    def is_blackjack(self):
        return self.can_blackjack and len(self.cards) == 2 and self.value() == 21

    def is_soft(self):
        total = 0
        aces = 0
        for card in self.cards:
            if card.rank == 'A':
                aces += 1
            total += self.RANK_MAP[card.rank]

        while total > 21 and aces > 0:
            total -= 10
            aces -= 1

        # True if any ace is counted as 11
        return aces > 0

    def is_hard(self):
        return not self.is_soft()

    def is_bust(self):
        return self.value() > 21

    def can_split(self):
        return len(self.cards) == 2 and self.cards[0].rank == self.cards[1].rank

    def can_double(self):
        return len(self.cards) == 2 and self.is_active and not self.is_split_aces

    def __str__(self):
        string = ''
        for card in self.cards:
            string += str(card) + ', '

        # Omits the last comma
        return string[:-2]
