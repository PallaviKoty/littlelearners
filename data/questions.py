"""Word lists and prompts for the worksheets. All content here is original."""

# Rhyme families: every word in a family rhymes with the others.
RHYME_FAMILIES = [
    ["cat", "hat", "bat", "mat"], ["dog", "log", "frog", "fog"], ["sun", "bun", "fun", "run"],
    ["bee", "tree", "key", "sea"], ["star", "car", "jar", "bar"], ["pen", "hen", "ten", "men"],
    ["cake", "lake", "bake", "snake"], ["bed", "red", "head", "sled"], ["ball", "wall", "tall", "call"],
    ["pig", "wig", "big", "dig"], ["cup", "pup", "up"], ["box", "fox", "socks"],
]

# Simple words for word recognition (short words first).
EASY_WORDS = ["cat", "dog", "sun", "hat", "bus", "pig", "cup", "bed", "red", "big", "hen", "box", "map", "van"]
HARD_WORDS = ["frog", "duck", "tree", "fish", "star", "moon", "ball", "book", "cake", "milk", "bird", "boat"]

# Clue puzzles: prompt -> (icons that fit, icons that clearly do NOT fit).
CLUES = {
    "Circle the one that can fly.": (["rocket", "bird", "balloon"],
                                     ["car", "bus", "tree", "house", "flower", "apple", "castle", "crown"]),
    "Circle the one that can swim.": (["fish", "whale", "boat"],
                                      ["car", "bus", "tree", "house", "flower", "apple", "cupcake", "castle"]),
    "Circle the one that has wheels.": (["car", "bus"],
                                        ["boat", "fish", "tree", "house", "flower", "apple", "moon", "star"]),
    "Circle the one that grows in a garden.": (["tree", "flower", "carrot"],
                                               ["car", "bus", "boat", "rocket", "balloon", "cloud", "fish"]),
    "Circle the one you can eat.": (["apple", "cupcake", "carrot", "lemon"],
                                    ["car", "bus", "boat", "rocket", "tree", "house", "moon", "star", "crown"]),
    "Circle the one you can see in the sky at night.": (["moon", "star"],
                                                        ["car", "bus", "apple", "house", "fish", "flower", "tree"]),
    "Circle the one that gives us light and warmth.": (["sun"],
                                                       ["car", "bus", "fish", "apple", "house", "cupcake", "boat"]),
    "Circle the one that has petals.": (["flower"], ["apple", "tree", "car", "bus", "house", "boat"]),
}

DRAW_COMPLETE = [
    ("sun", "Give the sun a happy face. Draw its rays."), ("cat", "Draw a tail and a basket for the cat."),
    ("house", "Draw a garden and a path for the house."), ("car", "Draw a road and somewhere for the car to go."),
    ("tree", "Draw fruit and birds on the tree."), ("balloon", "Draw other balloons and a happy party."),
    ("fish", "Draw bubbles and friends for the fish."), ("flower", "Draw a garden full of flowers."),
    ("rocket", "Draw stars and planets for the rocket."), ("boat", "Draw waves and fish for the boat."),
    ("cloud", "Draw rain or a rainbow."), ("castle", "Draw a flag and a drawbridge."),
]

SYMMETRIC_ICONS = ["heart", "apple", "star", "balloon", "rocket", "crown", "castle", "cupcake", "bug", "tree", "cat"]

STORY_STARTS = [
    "One day a little {a} found a tiny door. What was behind it?",
    "A brave {a} went on an adventure. What happened next?",
    "The {a} made a new friend. Who was it?",
    "A little {a} lost its way home. How did it find it?",
    "The {a} woke up and found a surprise. What was it?",
    "A little {a} wanted to go to the moon. How did it get there?",
]

COLOUR_NAMES = ["red", "blue", "yellow", "green", "orange", "purple", "pink"]
ORDINALS = ["first", "second", "third", "fourth", "fifth", "sixth"]

CREATIVE_NUMBER_PROMPTS = [
    "Draw {n} things that you love.", "Turn the number {n} into a picture.",
    "Draw {n} things you can find in a park.", "Draw {n} things you can eat.",
]
CREATIVE_LETTER_PROMPTS = [
    "Draw something that starts with the letter {L}.", "Turn the letter {L} into a picture.",
    "Draw two things that start with the letter {L}.",
]
