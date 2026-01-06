from hand import Hand
from cards import Card
from math import floor

class Player:
    def __init__(self, hands):
        self.STARTING_BALANCE = 5000
        self.balance = self.STARTING_BALANCE
        self.betting_unit = 0.0025
        self.bet_amount = 0
        self.hands: list[Hand] = hands

        self.running_count = 0
        self.true_count = 0

        self.MINIMUM_BET = 15

        # HighLow counting system
        self.count_map = {
            '2': 1, '3': 1, '4': 1, '5': 1, '6': 1,
            '7': 0, '8': 0, '9': 0,
            '10': -1, 'J': -1, 'Q': -1, 'K': -1, 'A': -1
        }

        # Basic Strategy modeled as a nested dict
        # H - Hit, S - Stand. D - Double Down if possible or hit
        # DS - Double down if possible or stand
        # To access values: self.MAP[player_hand][dealer_upcard] -> decision
        # TEMPLATE: {'2': '', '3': '', '4': '', '5': '', '6': '', '7': '', '8': '', '9': '', '10': '', 'A': ''},
        self.HARD_TOTAL_BASIC_STRATEGY_MAP = {
            '4': {'2': 'H', '3': 'H', '4': 'H', '5': 'H', '6': 'H', '7': 'H', '8': 'H', '9': 'H', '10': 'H',
                    'A': 'H'},
            '5': {'2': 'H', '3': 'H', '4': 'H', '5': 'H', '6': 'H', '7': 'H', '8': 'H', '9': 'H', '10': 'H',
                    'A': 'H'},
            '6': {'2': 'H', '3': 'H', '4': 'H', '5': 'H', '6': 'H', '7': 'H', '8': 'H', '9': 'H', '10': 'H',
                    'A': 'H'},
            '7': {'2': 'H', '3': 'H', '4': 'H', '5': 'H', '6': 'H', '7': 'H', '8': 'H', '9': 'H', '10': 'H',
                    'A': 'H'},
            '8': {'2': 'H', '3': 'H', '4': 'H', '5': 'H', '6': 'H', '7': 'H', '8': 'H', '9': 'H', '10': 'H',
                    'A': 'H'},
            '9': {'2': 'H', '3': 'D', '4': 'D', '5': 'D', '6': 'D', '7': 'H', '8': 'H', '9': 'H', '10': 'H',
                  'A': 'H'},
            '10': {'2': 'D', '3': 'D', '4': 'D', '5': 'D', '6': 'D', '7': 'D', '8': 'D', '9': 'D', '10': 'H',
                   'A': 'H'},
            '11': {'2': 'D', '3': 'D', '4': 'D', '5': 'D', '6': 'D', '7': 'D', '8': 'D', '9': 'D', '10': 'D',
                   'A': 'H'},
            '12': {'2': 'H', '3': 'H', '4': 'S', '5': 'S', '6': 'S', '7': 'H', '8': 'H', '9': 'H', '10': 'H',
                   'A': 'H'},
            '13': {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'H', '8': 'H', '9': 'H', '10': 'H',
                   'A': 'H'},
            '14': {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'H', '8': 'H', '9': 'H', '10': 'H',
                   'A': 'H'},
            '15': {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'H', '8': 'H', '9': 'H', '10': 'H',
                   'A': 'H'},
            '16': {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'H', '8': 'H', '9': 'H', '10': 'H',
                   'A': 'H'},
            '17': {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'S', '8': 'S', '9': 'S', '10': 'S',
                   'A': 'S'},

        }
        self.SOFT_TOTAL_BASIC_STRATEGY_MAP = {
            'A2': {'2': 'H', '3': 'H', '4': 'H', '5': 'D', '6': 'D', '7': 'H', '8': 'H', '9': 'H', '10': 'H',
                   'A': 'H'},
            'A3': {'2': 'H', '3': 'H', '4': 'H', '5': 'D', '6': 'D', '7': 'H', '8': 'H', '9': 'H', '10': 'H',
                   'A': 'H'},
            'A4': {'2': 'H', '3': 'H', '4': 'D', '5': 'D', '6': 'D', '7': 'H', '8': 'H', '9': 'H', '10': 'H',
                   'A': 'H'},
            'A5': {'2': 'H', '3': 'H', '4': 'D', '5': 'D', '6': 'D', '7': 'H', '8': 'H', '9': 'H', '10': 'H',
                   'A': 'H'},
            'A6': {'2': 'H', '3': 'D', '4': 'D', '5': 'D', '6': 'D', '7': 'H', '8': 'H', '9': 'H', '10': 'H',
                   'A': 'H'},
            'A7': {'2': 'S', '3': 'DS', '4': 'DS', '5': 'DS', '6': 'DS', '7': 'S', '8': 'S', '9': 'H', '10': 'H', 'A': 'H'},
            'A8': {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'S', '8': 'S', '9': 'S', '10': 'S',
                   'A': 'S'},
            'A9': {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'S', '8': 'S', '9': 'S', '10': 'S',
                   'A': 'S'},
        }
        # Y - Split, N - Don't split
        # YN - Split if you can double after split
        self.PAIR_SPLIT_BASIC_STRATEGY_MAP = {
            '2': {'2': 'YN', '3': 'YN', '4': 'Y', '5': 'Y', '6': 'Y', '7': 'Y', '8': 'N', '9': 'N', '10': 'N',
                  'A': 'N'},
            '3': {'2': 'YN', '3': 'YN', '4': 'Y', '5': 'Y', '6': 'Y', '7': 'Y', '8': 'N', '9': 'N', '10': 'N',
                  'A': 'N'},
            '4': {'2': 'N', '3': 'N', '4': 'N', '5': 'YN', '6': 'YN', '7': 'N', '8': 'N', '9': 'N', '10': 'N',
                  'A': 'N'},
            '5': {'2': 'N', '3': 'N', '4': 'N', '5': 'N', '6': 'N', '7': 'N', '8': 'N', '9': 'N', '10': 'N',
                  'A': 'N'},
            '6': {'2': 'YN', '3': 'Y', '4': 'Y', '5': 'Y', '6': 'Y', '7': 'N', '8': 'N', '9': 'N', '10': 'N',
                  'A': 'N'},
            '7': {'2': 'Y', '3': 'Y', '4': 'Y', '5': 'Y', '6': 'Y', '7': 'Y', '8': 'N', '9': 'N', '10': 'N',
                  'A': 'N'},
            '8': {'2': 'Y', '3': 'Y', '4': 'Y', '5': 'Y', '6': 'Y', '7': 'Y', '8': 'Y', '9': 'Y', '10': 'Y',
                  'A': 'Y'},
            '9': {'2': 'Y', '3': 'Y', '4': 'Y', '5': 'Y', '6': 'Y', '7': 'N', '8': 'Y', '9': 'Y', '10': 'N',
                  'A': 'N'},
            '10': {'2': 'N', '3': 'N', '4': 'N', '5': 'N', '6': 'N', '7': 'N', '8': 'N', '9': 'N', '10': 'N',
                   'A': 'N'},
            'A': {'2': 'Y', '3': 'Y', '4': 'Y', '5': 'Y', '6': 'Y', '7': 'Y', '8': 'Y', '9': 'Y', '10': 'Y',
                  'A': 'Y'},
        }
        # Deviations / "Illustrious 18" modeled as a dict
        # Syntax:
        # KEY -> Hard hand count, Dealer Upcard:
        # VALUE -> (true count threshold, deviation)
        # TT represents double tens, and a hard count of 20
        # SP = Split
        self.DEVIATIONS_MAP = {
            '16,10': (0, 'S'),
            '15,10': (4, 'S'),
            'TT,5': (5, 'SP'),
            'TT,6': (4, 'SP'),
            '10,10': (4, 'D'),
            '12,3': (2, 'S'),
            '12,2': (3, 'S'),
            '11,A': (1, 'D'),
            '9,2': (1, 'D'),
            '10,A': (4, 'D'),
            '9,7': (3, 'D'),
            '16,9': (5, 'S'),
            '13,2': (-1, 'S'),
            '12,4': (0, 'S'),
            '12,5': (-2, 'S'),
            '12,6': (-1, 'S'),
            '13,3': (-2, 'S')
        }

    # Update to adjust to the true count
    def place_bet(self):
        self.bet_amount = self.betting_unit * self.balance
        max_bet = round(0.25 * self.balance)

        # Bet increases exponentially
        if self.true_count >= 4:
            self.bet_amount *= 16
        elif self.true_count >= 3:
            self.bet_amount *= 8
        elif self.true_count >= 2:
            self.bet_amount *= 4
        elif self.true_count >= 1:
            self.bet_amount *= 2
        if self.true_count <= 0:
            self.bet_amount /= 2


        self.bet_amount = int(round(self.bet_amount, 2))
        self.bet_amount = max(self.MINIMUM_BET, min(self.bet_amount, max_bet))

        print(f'Bet has been placed: ${self.bet_amount:.2f}')


    def observe_card(self, card):
        self.running_count += self.count_map[card.rank]

    def update_true_count(self, decks_left):
        self.true_count = floor(self.running_count / decks_left if decks_left > 0 else 0)

    def decide(self, hand: Hand, dealer_upcard: Card):
        hand_value = hand.value()
        upcard_rank = dealer_upcard.rank
        if upcard_rank in ['J', 'Q', 'K']:
            upcard_rank = '10'

        deviation_key = self.get_deviation_str(hand, dealer_upcard)

        # Check deviations that DON'T involve pairs & splits
        if deviation_key in self.DEVIATIONS_MAP:
            threshold = self.DEVIATIONS_MAP[deviation_key][0]
            deviation = self.DEVIATIONS_MAP[deviation_key][1]

            if not ('TT' in deviation_key and hand.can_split()):
                if self.true_count >= threshold:
                    print('Player has DEVIATED from basic strategy')
                    decision = deviation
                    return self.get_decision(decision, hand)

        if hand.can_split():
            # Split Deviation check
            if hand.cards[0].rank in ['10', 'J', 'Q', 'K']:
                deviation_key = f'TT,{upcard_rank}'

                if deviation_key in self.DEVIATIONS_MAP:
                    threshold = self.DEVIATIONS_MAP[deviation_key][0]
                    deviation = self.DEVIATIONS_MAP[deviation_key][1]

                    if self.true_count >= threshold:
                        print('Player has DEVIATED from basic strategy')
                        return self.get_decision(deviation, hand)

            # Normal split lookup
            pair_rank = hand.cards[0].rank

            if pair_rank in self.PAIR_SPLIT_BASIC_STRATEGY_MAP:
                decision = self.PAIR_SPLIT_BASIC_STRATEGY_MAP[pair_rank][upcard_rank]
                return self.get_decision(decision, hand)


        if hand.is_hard():
            if 4 <= hand_value <= 17:
                if str(hand_value) in self.HARD_TOTAL_BASIC_STRATEGY_MAP:
                    decision = self.HARD_TOTAL_BASIC_STRATEGY_MAP[str(hand_value)][upcard_rank]
                    return self.get_decision(decision, hand)

        if hand.is_soft():
            soft_total = hand.soft_value()
            if soft_total:
                non_ace_value = soft_total - 11
                if 2 <= non_ace_value <= 9:
                    soft_str = 'A' + str(non_ace_value)

                    if soft_str in self.SOFT_TOTAL_BASIC_STRATEGY_MAP:
                        decision = self.SOFT_TOTAL_BASIC_STRATEGY_MAP[soft_str][upcard_rank]
                        return self.get_decision(decision, hand)

        # Ultimate fallback
        if hand_value >= 18:
            return 'STAND'
        elif hand_value < 17:
            return 'HIT'
        else:
            return 'STAND'

    @staticmethod
    def get_decision(decision: str, hand: Hand):
        if decision == 'H':
            return 'HIT'
        elif decision == 'S':
            return 'STAND'
        elif decision == 'Y' or decision == 'SP':
            return 'SPLIT'
        elif decision == 'D':
            if hand.can_double():
                return 'DOUBLE'
            else:
                return 'HIT'
        elif decision == 'DS':
            if hand.can_double():
                return 'DOUBLE'
            else:
                return 'STAND'
        elif decision == 'YN':
            return 'SPLIT'
        # Emergency fallback that shouldn't happen
        else:
            return 'STAND'

    @staticmethod
    def get_deviation_str(hand: Hand, dealer_upcard: Card):
        dealer_upcard_rank = dealer_upcard.rank
        if dealer_upcard_rank in ['J', 'Q', 'K']:
            dealer_upcard_rank = '10'

        if hand.can_split() and hand.cards[0].rank in ['10', 'J', 'Q', 'K']:
            dev_str = f'TT,{dealer_upcard_rank}'
        else:
            dev_str = f'{hand.value()},{dealer_upcard_rank}'

        return dev_str

    def decide_insurance(self):
        if self.true_count >= 3:
            return 'INSURANCE'
        else:
            return 'NO_INSURANCE'