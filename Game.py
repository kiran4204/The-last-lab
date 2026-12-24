"""The Last Lab: a text adventure where you escape a locked college building."""

import random

MAX_TRIES = 3
MOVE_LIMIT = 20

MAP = r"""
  +-----------+        +------------+        +------------+
  |    LAB    |--door--|  CORRIDOR  |--------| STORE ROOM |
  +-----------+        +------------+        +------------+
                             |
                          stairs
                             |
                       +------------+
                       | MAIN GATE  |---> FREEDOM
                       +------------+
"""

PICTURES = {
    "lab": r"""
      _______        _______
     | ^_    |      | ^_    |
     |_______|      |_______|
   ____|___|__________|___|____
  |____________________________|
    ||                      ||
""",
    "desk": r"""
   __________________
  |   ____________   |
  |  |    -o-     |  |
  |  |____________|  |
  |__________________|
""",
    "keypad": r"""
   +-------+
   | _ _ _ |
   | 1 2 3 |
   | 4 5 6 |
   | 7 8 9 |
   |   0   |
   +-------+
""",
    "stairs": r"""
   ___
      |___
          |___
              |___
""",
    "gate": r"""
   |---|---|---|---|
   |   |   |   |   |
   |   |  [#]  |   |
   |___|___|___|___|
""",
    "win": r"""
        \   |   /
      ---  ( )  ---
        /   |   \
   ~~~~~~~~~~~~~~~~~~~
""",
    "lose": r"""
     !!!  ALARM  !!!
         .---.
        /     \
       |_______|
""",
}


def choose(options):
    """Show numbered options and return the key of the one picked."""
    for number, (text, _) in enumerate(options, start=1):
        print(f"  {number}. {text}")
    print("  (m = map, i = inventory, q = quit)")

    while True:
        answer = input("> ").strip().lower()
        if answer in ("m", "i", "q"):
            return answer
        for number, (_, key) in enumerate(options, start=1):
            if answer == str(number):
                return key
        print(f"Type a number from 1 to {len(options)}, or m, i, q.")


def describe(room, items, code):
    """Return the picture, description and options for a room."""
    if room == "lab":
        return ("lab", "You are in the computer lab. It is night and the door is locked.",
                [("Search the desk", "desk"),
                 ("Check the computer", "computer"),
                 ("Go to the door", "door")])
    if room == "desk":
        text = f"The drawer is empty apart from the note: 'Door code: {code}'"
        if "torch" not in items:
            items.append("torch")
            text = f"You find a TORCH and a note: 'Door code: {code}'"
        return ("desk", text, [("Go back", "lab")])
    if room == "computer":
        text = "The screen says: 'The gate key was last seen in the store room.'"
        if "seen computer" not in items:
            items.append("seen computer")
            text += "\nA small light is blinking behind the monitor."
        elif "battery" not in items:
            items.append("battery")
            text += "\nYou look behind the monitor and pull out a spare BATTERY."
        return ("lab", text, [("Go back", "lab")])
    if room == "door":
        if "open door" in items:
            return (None, "The door is already open.",
                    [("Walk into the corridor", "corridor"), ("Go back", "lab")])
        return ("keypad", "The door has a keypad asking for a 4-digit code.",
                [("Type a code", "keypad"),
                 ("Go back", "lab")])
    if room == "corridor":
        return (None, "You are in a long, quiet corridor.",
                [("Open the store room", "store"),
                 ("Go down the stairs", "stairs"),
                 ("Return to the lab", "lab")])
    if room == "store":
        if "torch" not in items:
            return (None, "It is pitch black. You can't see anything. You need a light.",
                    [("Go back", "corridor")])
        text = "Your torch lights up empty shelves."
        if "key" not in items:
            items.append("key")
            text = "Your torch catches something shiny. You pick up the GATE KEY."
        return (None, text, [("Go back", "corridor")])
    if room == "stairs":
        return ("stairs", "At the bottom of the stairs is the main gate.",
                [("Try the gate", "gate"),
                 ("Go back up", "corridor")])
    if room == "gate":
        if "key" in items:
            if "battery" in items:
                return ("win", "Beside the gate sits an old robot. You fit the battery and it wakes up! "
                        "It walks you home.\nSECRET ENDING: The Robot Friend.", [])
            return ("win", "The key turns. The gate swings open. You escaped. "
                    "ENDING: The Escape.", [])
        return ("gate", "The gate is locked. There is a keyhole.",
                [("Go back up", "corridor")])
    return ("lose", "Too many wrong codes. The guard finds you. ENDING: The Alarm.", [])


def use_keypad(items, tries_left, secret_code):
    """Ask for the code. Return the next room and the tries left."""
    code = input("Enter the code: ").strip()
    if code == secret_code:
        print("Beep! The door unlocks.")
        items.append("open door")
        return "corridor", tries_left

    tries_left -= 1
    if tries_left == 0:
        return "alarm", tries_left
    print(f"Wrong code. Tries left: {tries_left}")
    return "door", tries_left


def play():
    """Play one game from start to finish."""
    print("=== THE LAST LAB ===")
    print(MAP)
    room = "lab"
    items = []
    tries_left = MAX_TRIES
    moves = 0
    secret_code = f"{random.randint(0, 9999):04d}"
    print(f"The guard arrives in {MOVE_LIMIT} moves. Get out before then!")

    while True:
        picture, text, options = describe(room, items, secret_code)
        if picture:
            print(PICTURES[picture])
        print(text)
        if not options:
            print(f"Moves taken: {moves}")
            return

        if moves >= MOVE_LIMIT:
            print(PICTURES["lose"])
            print("Time is up. The guard finds you. ENDING: Caught.")
            return

        print(f"Moves left: {MOVE_LIMIT - moves}")
        choice = choose(options)
        while choice in ("m", "i"):
            if choice == "m":
                print(MAP)
            else:
                carried = [item for item in items if item not in ("open door", "seen computer")]
                print("You are carrying:", ", ".join(carried) or "nothing")
            choice = choose(options)

        if choice == "q":
            return
        moves += 1
        if choice == "keypad":
            room, tries_left = use_keypad(items, tries_left, secret_code)
        else:
            room = choice


def main():
    try:
        while True:
            play()
            if input("\nPlay again? (y/n) ").strip().lower() != "y":
                break
    except (KeyboardInterrupt, EOFError):
        print()
    print("Goodbye!")


if __name__ == "__main__":
    main()
