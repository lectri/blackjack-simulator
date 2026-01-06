import random

class Deck:
    def __init__(self, num_decks=1):
        self.SUITS = ['Hearts', 'Diamonds', 'Clubs', 'Spades']
        self.RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
        self.cards: list[Card] = []
        self.num_decks = num_decks

        self.create_deck()
        self.shuffle()

    def create_deck(self):
        self.cards = []

        for i in range(self.num_decks):
            for suit in self.SUITS:
                for rank in self.RANKS:
                    self.cards.append(Card(suit, rank))

    def draw_card(self):
        return self.cards.pop()

    def shuffle(self):
        random.shuffle(self.cards)

    def cards_remaining(self):
        return len(self.cards)


class Card:
    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank

    def __str__(self):
        return f'{self.rank} of {self.suit}'