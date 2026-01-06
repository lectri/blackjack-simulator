from player import Player
from dealer import Dealer
from cards import Deck
from hand import Hand

class Game:
    def __init__(self, total_rounds, num_decks=6):
        self.player = Player([])
        self.dealer = Dealer()
        self.deck = Deck(num_decks)
        self.num_decks = num_decks
        self.penetration = 0.75  # reshuffle at 75% usage

        self.total_rounds = total_rounds
        self.rounds = 0
        self.wins = 0
        self.losses = 0
        self.draws = 0
        self.insurance_wins = 0
        self.insurance_losses = 0

        self.loop()

    def loop(self):
        while self.rounds < self.total_rounds:
            self.rounds += 1

            print('=' * 40)
            print(f'Round {self.rounds} of {self.total_rounds}')
            print(f'Current balance: {self.player.balance:.2f}')
            print(f'Running count: {self.player.running_count}')
            print(f'True count: {self.player.true_count}')
            print('=' * 40)

            self.start_round()

            if not self.dealer.hand.is_blackjack():
                self.handle_player_turns()
                # Only dealer plays if player has active hands
                if any(not hand.is_bust() for hand in self.player.hands):
                    self.handle_dealer_turn()

                self.resolve_bets()

            self.clean_up_round()

            if self.player.balance <= 0:
                print('GAME OVER: Player has run out of money!')
                break

        self.print_stats()

    def clean_up_round(self):
        self.player.hands = []
        self.dealer.hand = Hand([])
        self.dealer.visible_card = None
        self.dealer.hidden_card = None

    def needs_shuffle(self):
        total_cards = 52 * self.num_decks
        cards_used = total_cards - self.deck.cards_remaining()
        return cards_used >= 52 * self.penetration

    def decks_left(self):
        cards_remaining = self.deck.cards_remaining()
        return cards_remaining / 52

    def start_round(self):
        if self.needs_shuffle():
            self.deck.cards = []
            self.deck.create_deck()
            self.deck.shuffle()

            self.player.running_count = 0
            print('DECK SHUFFLED')

        self.player.update_true_count(self.decks_left())
        self.player.place_bet()
        self.deal_initial_cards()

        if self.dealer.visible_card.rank == 'A':
            print('Dealer upcard is ace: Insurance offered')

            for hand in self.player.hands:
                insurance_decision = self.player.decide_insurance()

                if insurance_decision == 'INSURANCE':
                    hand.is_insured = True

                    insurance_cost = hand.bet / 2
                    self.player.balance -= insurance_cost
                    hand.insurance_cost = insurance_cost

                    print(f'Player accepts insurance:  ${insurance_cost:.2f} (half of bet)')
                else:
                    hand.is_insured = False
                    print('Player declines insurance')

        # Check dealer blackjack
        if self.dealer.hand.is_blackjack():
            self.player.observe_card(self.dealer.hidden_card)
            self.resolve_bets()

    def deal_initial_cards(self):
        print('Dealing...')

        self.player.hands = [Hand([], bet=self.player.bet_amount)]
        self.dealer.hand = Hand([])
        player_hand = self.player.hands[0]

        # Player Card 1
        card = self.deck.draw_card()
        player_hand.add_card(card)
        self.player.observe_card(card)

        # Dealer visible card
        card = self.deck.draw_card()
        self.dealer.hand.add_card(card)
        self.dealer.visible_card = card
        self.player.observe_card(card)

        # Player Card 2
        card = self.deck.draw_card()
        player_hand.add_card(card)
        self.player.observe_card(card)

        # Dealer hidden card
        card = self.deck.draw_card()
        self.dealer.hand.add_card(card)
        self.dealer.hidden_card = card

        print('Player hand: ' + str(player_hand))
        print('Dealer hand: ' + str(self.dealer.visible_card) + ' + Hole card')

    def handle_player_turns(self):
        print('Player is now deciding...')

        i = 0
        while i < len(self.player.hands):
            hand = self.player.hands[i]

            while hand.is_active:
                print(f'Player\'s hand: {str(hand)} ({hand.value()})')
                decision = self.player.decide(hand, self.dealer.visible_card)

                if decision == 'HIT':
                    card = self.deck.draw_card()
                    hand.add_card(card)
                    self.player.observe_card(card)
                    print('Player hit')
                    print(f'Player hand: {str(hand)} ({hand.value()})')

                    if hand.is_bust():
                        hand.is_active = False
                        print('Hand busted!')

                elif decision == 'STAND':
                    hand.is_active = False
                    print('Player stands')

                elif decision == 'DOUBLE' and hand.can_double():
                    hand.bet *= 2
                    card = self.deck.draw_card()
                    hand.add_card(card)
                    self.player.observe_card(card)
                    hand.is_active = False

                    print('Player doubled down')
                    print(f'Player hand: {str(hand)} ({hand.value()})')

                elif decision == 'SPLIT' and hand.can_split():
                    card1, card2 = hand.cards[0], hand.cards[1]
                    is_aces = card1.rank == 'A'

                    print('Player split, has double aces?: ' + ('Yes' if is_aces else 'No'))
                    print(f'\n=== SPLITTING {card1.rank}s ===')
                    print(f'Original hand: {str(hand)} (Value: {hand.value()})')
                    print(f'Bet: ${hand.bet:.2f}')
                    print(f'Split type: {"Aces" if is_aces else "Normal pair"}')
                    print(f'Creating two new hands with ${hand.bet:.2f} each')

                    new_card1, new_card2 = self.deck.draw_card(), self.deck.draw_card()
                    self.player.observe_card(new_card1)
                    self.player.observe_card(new_card2)

                    hand1 = Hand([card1, new_card1], bet=hand.bet)
                    hand2 = Hand([card2, new_card2], bet=hand.bet)

                    # Split Ace handling
                    if is_aces:
                        for h in (hand1, hand2):
                            h.can_blackjack = False
                            h.is_split_aces = True
                            h.is_active = False
                            print(f'Split Aces: {card1.rank} + {new_card1.rank} and {card2.rank} + {new_card2.rank}')
                            print(f'Note: Split Aces get one card each, cannot hit or double')


                    else:
                        for h in (hand1, hand2):
                            h.can_blackjack = True
                            h.is_active = True
                        print(f'Split hands: {card1.rank} + {new_card1.rank} and {card2.rank} + {new_card2.rank}')
                        print(f'Both hands are active and can be played')

                    self.player.hands.pop(i)
                    self.player.hands.insert(i, hand2)
                    self.player.hands.insert(i, hand1)

                    print(f'Now have {len(self.player.hands)} hands total')
                    print('=== END SPLIT ===\n')

                    break  # immediately play first split hand

            i += 1

    def handle_dealer_turn(self):
        self.player.observe_card(self.dealer.hidden_card)
        while self.dealer.must_hit():
            card = self.deck.draw_card()
            self.dealer.hand.add_card(card)
            self.player.observe_card(card)

        print(f'Dealer hand: {str(self.dealer.hand)} ({self.dealer.hand.value()})')

    def resolve_bets(self):
        dealer_total = self.dealer.hand.value()
        dealer_bust = dealer_total > 21
        dealer_blackjack = self.dealer.hand.is_blackjack()

        # Outcomes are counted to handle whether
        # a split hand counts as a ROUND win loss or push
        outcomes = []

        for hand in self.player.hands:
            if hand.is_insured:
                insurance_win = hand.insurance_cost * 2
                if dealer_blackjack:
                    self.player.balance += insurance_win
                    self.insurance_wins += 1
                    print(f'Player wins insurance, breaks even on bet ${insurance_win:.2f}')
                else:
                    self.insurance_losses += 1
                    print(f'Player loses insurance: -${hand.insurance_cost:.2f}')
            if hand.is_bust():
                self.player.balance -= hand.bet
                outcomes.append('loss')
            elif hand.is_blackjack():
                if dealer_blackjack:
                    outcomes.append('push')
                else:
                    self.player.balance += hand.bet * 1.5
                    outcomes.append('win')
            elif dealer_bust or hand.value() > dealer_total:
                self.player.balance += hand.bet
                outcomes.append('win')
            elif hand.value() < dealer_total:
                self.player.balance -= hand.bet
                outcomes.append('loss')
            elif dealer_total == hand.value():
                outcomes.append('push')


        wins = outcomes.count('win')
        losses = outcomes.count('loss')

        if wins > 0 and losses == 0:
            self.wins += 1
            print('Player has WON this round')
        elif losses > 0 and wins == 0:
            self.losses += 1
            print('Player has LOST this round')
        else:
            self.draws += 1
            print('Player has PUSHED this round')

    def print_stats(self):
        print('='*40)
        print(f'Final balance: ${self.player.balance:.2f}')
        print(f'Net profit: ${(self.player.balance - self.player.STARTING_BALANCE):.2f}')
        print('Wins: ', self.wins)
        print('Losses: ', self.losses)
        print('Pushes:  ', self.draws)
        print('Insurance wins: ', self.insurance_wins)
        print('Insurance losses: ', self.insurance_losses)

        if self.rounds > 0:
            print(f'Win rate: {self.wins / self.rounds :.2%}')
        else:
            print('Win rate: N/A')

    def get_stats(self):
        return {'wins': self.wins, 'losses': self.losses, 'draws': self.draws,
                'balance': self.player.balance,
                'profit': (self.player.balance - self.player.STARTING_BALANCE),
                'insurance_wins': self.insurance_wins,
                'insurance_losses': self.insurance_losses}