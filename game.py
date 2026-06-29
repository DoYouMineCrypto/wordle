import random
import json
import os
from words import ANSWERS, VALID_GUESSES

# --- Colors (ANSI escape codes) ---
GREEN  = "\033[42m\033[30m"  # green background, black text
YELLOW = "\033[43m\033[30m"  # yellow background, black text
GRAY   = "\033[100m\033[37m" # dark gray background, light text
RESET  = "\033[0m"
BOLD   = "\033[1m"

STATS_FILE = os.path.join(os.path.dirname(__file__), "stats.json")
MAX_GUESSES = 6
WORD_LENGTH = 5


def load_stats():
    if os.path.exists(STATS_FILE):
        with open(STATS_FILE) as f:
            return json.load(f)
    return {"played": 0, "wins": 0, "streak": 0, "best_streak": 0}


def save_stats(stats):
    with open(STATS_FILE, "w") as f:
        json.dump(stats, f)


def print_stats(stats):
    print(f"\n{BOLD}--- Your Stats ---{RESET}")
    print(f"  Played : {stats['played']}")
    win_pct = int(stats['wins'] / stats['played'] * 100) if stats['played'] else 0
    print(f"  Win %  : {win_pct}%")
    print(f"  Streak : {stats['streak']}")
    print(f"  Best   : {stats['best_streak']}")


def color_guess(guess, answer):
    """
    Return a colored string showing how close the guess is.
    Green  = right letter, right spot
    Yellow = right letter, wrong spot
    Gray   = letter not in word
    """
    result = []
    answer_letters = list(answer)
    guess_letters  = list(guess)
    colors = [""] * WORD_LENGTH

    # First pass: find greens
    for i in range(WORD_LENGTH):
        if guess_letters[i] == answer_letters[i]:
            colors[i] = GREEN
            answer_letters[i] = None   # mark as used
            guess_letters[i]  = None

    # Second pass: find yellows
    for i in range(WORD_LENGTH):
        if guess_letters[i] is None:
            continue
        if guess_letters[i] in answer_letters:
            colors[i] = YELLOW
            answer_letters[answer_letters.index(guess_letters[i])] = None
        else:
            colors[i] = GRAY

    # Build the colored output
    for i in range(WORD_LENGTH):
        letter = guess[i].upper()
        result.append(f"{colors[i]} {letter} {RESET}")

    return "  " + "".join(result)


def print_keyboard(guesses, answer):
    """Show which letters have been used and their status."""
    all_letters = "qwertyuiop asdfghjkl zxcvbnm"
    letter_colors = {}

    for guess in guesses:
        for i, letter in enumerate(guess):
            if letter == answer[i]:
                letter_colors[letter] = GREEN
            elif letter in answer and letter_colors.get(letter) != GREEN:
                letter_colors[letter] = YELLOW
            elif letter not in letter_colors:
                letter_colors[letter] = GRAY

    print()
    for char in all_letters:
        if char == " ":
            print()
        elif char in letter_colors:
            print(f"{letter_colors[char]} {char.upper()} {RESET}", end="")
        else:
            print(f" {char.upper()} ", end="")
    print("\n")


def get_guess(guesses, valid_words):
    """Ask the player for a valid 5-letter guess."""
    while True:
        try:
            guess = input("  Your guess: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\n\nThanks for playing!")
            raise SystemExit

        if len(guess) != WORD_LENGTH:
            print(f"  Please enter a {WORD_LENGTH}-letter word.")
            continue
        if guess not in valid_words:
            print("  Not in word list. Try again.")
            continue
        return guess


def play_game():
    answer = random.choice(ANSWERS)
    guesses = []
    won = False

    print(f"\n{BOLD}=== WORDLE ==={RESET}")
    print(f"Guess the {WORD_LENGTH}-letter word in {MAX_GUESSES} tries.")
    print("Green = right spot  |  Yellow = wrong spot  |  Gray = not in word\n")

    while len(guesses) < MAX_GUESSES:
        print(f"  Guess {len(guesses) + 1}/{MAX_GUESSES}")

        # Show previous guesses
        for g in guesses:
            print(color_guess(g, answer))

        guess = get_guess(guesses, set(VALID_GUESSES))
        guesses.append(guess)
        print()

        if guess == answer:
            won = True
            break

    # Final board
    print(f"\n{BOLD}--- Result ---{RESET}")
    for g in guesses:
        print(color_guess(g, answer))
    print_keyboard(guesses, answer)

    if won:
        print(f"{BOLD}  You got it in {len(guesses)}! The word was: {answer.upper()}{RESET}")
    else:
        print(f"  The word was: {BOLD}{answer.upper()}{RESET}. Better luck next time!")

    return won


def main():
    stats = load_stats()

    while True:
        won = play_game()

        stats["played"] += 1
        if won:
            stats["wins"] += 1
            stats["streak"] += 1
            stats["best_streak"] = max(stats["streak"], stats["best_streak"])
        else:
            stats["streak"] = 0

        save_stats(stats)
        print_stats(stats)

        print()
        try:
            again = input("  Play again? (y/n): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            again = "n"

        if again != "y":
            print("\n  Thanks for playing!\n")
            break


if __name__ == "__main__":
    main()
