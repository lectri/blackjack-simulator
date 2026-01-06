# BLACKJACK RULES
# BLACKJACK PAYS 3:2 (1.5X)
# DEALER MUST DRAW TO 16 AND STAND ON ALL HARD 17'S
# DEALER MUST STAND ON SOFT 17

from game import Game

def main():
    rounds = 2000
    Game(rounds, 2)


if __name__ == '__main__':
    main()
