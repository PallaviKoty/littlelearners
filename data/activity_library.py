"""Catalogue of what the generator can make: categories, topics, worksheet types, themes and age limits.

To add a new activity: write a builder in core/worksheet_templates.py, register it in
BUILDERS there, then add its kind to KIND_INFO and to one or more topics below.
"""

AGE_GROUPS = ["3-4 years", "4-5 years", "5-6 years"]
DIFFICULTIES = ["Easy", "Standard", "Challenge"]
ACTIVITY_COUNTS = [5, 20, 30, 50]
PAPER_SIZES = ["A4", "US Letter"]
MIXED_TYPE = "Mixed practice"
MIXED_TOPIC = "Mixed - all topics"

WORKSHEET_TYPES = [
    "Matching", "Tracing", "Counting", "Fill in the blanks", "Multiple choice", "Connect the dots",
    "Find and circle", "Maze", "Pattern completion", "Sorting", "Picture sequencing", "Drawing and colouring",
]

THEMES = {
    "Animals": {"icons": ["cat", "bird", "fish", "bug", "whale", "bear", "fox", "bunny", "owl"], "accent": "#FF8A5B", "tint": "#FFF1E8", "emoji": "🐱"},
    "Nature": {"icons": ["flower", "tree", "sun", "cloud", "bug", "apple", "owl", "bunny"], "accent": "#4CAF50", "tint": "#EAF7EA", "emoji": "🌳"},
    "Space": {"icons": ["rocket", "star", "moon", "planet", "sun"], "accent": "#7C5CE0", "tint": "#EFEAFF", "emoji": "🚀"},
    "Under the sea": {"icons": ["fish", "whale", "boat", "star", "sun"], "accent": "#2A9DD8", "tint": "#E6F4FC", "emoji": "🐠"},
    "Transport": {"icons": ["car", "bus", "boat", "rocket", "balloon"], "accent": "#E5484D", "tint": "#FDECEC", "emoji": "🚌"},
    "Dinosaurs": {"icons": ["dino", "egg", "tree", "sun", "cloud"], "accent": "#2E9E6B", "tint": "#E6F7EF", "emoji": "🦕"},
    "Farm": {"icons": ["house", "apple", "tree", "sun", "bird", "carrot", "bunny"], "accent": "#D9890B", "tint": "#FFF5DC", "emoji": "🚜"},
    "Food": {"icons": ["apple", "cupcake", "carrot", "egg", "lemon"], "accent": "#E8508A", "tint": "#FFEAF2", "emoji": "🍎"},
    "Shapes and colours": {"icons": ["star", "heart", "balloon", "flower", "sun"], "accent": "#FF6B5B", "tint": "#FFF4E6", "emoji": "🔷"},
    "Fantasy": {"icons": ["castle", "crown", "star", "moon", "heart"], "accent": "#9B6BE0", "tint": "#F4ECFF", "emoji": "🏰"},
}

# kind -> worksheet type, and the youngest age group (0, 1 or 2) it suits.
KIND_INFO = {
    "count_objects": ("Counting", 0), "count_choose": ("Multiple choice", 0),
    "number_trace": ("Tracing", 0), "number_match": ("Matching", 0), "number_find": ("Find and circle", 0),
    "more_less": ("Find and circle", 0), "number_seq": ("Fill in the blanks", 0),
    "connect_dots": ("Connect the dots", 0), "addition": ("Fill in the blanks", 1),
    "subtraction": ("Fill in the blanks", 1), "number_pattern": ("Fill in the blanks", 1),
    "shape_find": ("Find and circle", 0), "shape_count": ("Counting", 0), "shape_match": ("Matching", 0),
    "shape_trace": ("Tracing", 0), "pattern_complete": ("Pattern completion", 0),
    "sort_count": ("Sorting", 0), "cut_paste": ("Sorting", 0),
    "size_compare": ("Find and circle", 0), "measure_compare": ("Find and circle", 0),
    "size_order": ("Picture sequencing", 0),
    "alphabet_find": ("Find and circle", 0), "alphabet_seq": ("Fill in the blanks", 0),
    "case_match": ("Matching", 1), "letter_trace": ("Tracing", 0),
    "beginning_sound": ("Multiple choice", 2), "picture_word": ("Matching", 2),
    "vocab_choice": ("Multiple choice", 2), "word_find": ("Find and circle", 2),
    "missing_letter": ("Fill in the blanks", 2), "rhyme": ("Multiple choice", 2),
    "line_trace": ("Tracing", 0), "path_follow": ("Tracing", 0), "lane_draw": ("Tracing", 0),
    "picture_match": ("Find and circle", 0), "spot_diff": ("Find and circle", 0),
    "odd_one_out": ("Find and circle", 0), "maze": ("Maze", 0), "clue_match": ("Multiple choice", 1),
    "draw_complete": ("Drawing and colouring", 0), "colour_by_rule": ("Drawing and colouring", 0),
    "finish_picture": ("Drawing and colouring", 0), "create_pattern": ("Drawing and colouring", 0),
    "story_end": ("Drawing and colouring", 0), "creative_numletter": ("Drawing and colouring", 0),
}

CATEGORIES = {
    "Numeracy": {
        "emoji": "🔢", "blurb": "Counting, numbers, shapes and patterns",
        "topics": {
            "Number recognition": ["number_find", "number_match"],
            "Counting": ["count_objects", "count_choose"],
            "Number tracing": ["number_trace"],
            "Number matching": ["number_match"],
            "More and less": ["more_less"],
            "Number sequencing": ["number_seq", "connect_dots"],
            "Simple addition": ["addition"],
            "Simple subtraction": ["subtraction"],
            "Shapes": ["shape_find", "shape_count", "shape_match", "shape_trace"],
            "Patterns": ["pattern_complete"],
            "Sorting": ["sort_count"],
            "Comparing sizes": ["size_compare"],
            "Basic measurement concepts": ["measure_compare", "size_order"],
        },
    },
    "Literacy": {
        "emoji": "🔤", "blurb": "Letters, sounds and first words",
        "topics": {
            "Alphabet recognition": ["alphabet_find", "alphabet_seq"],
            "Uppercase and lowercase matching": ["case_match"],
            "Letter tracing": ["letter_trace"],
            "Beginning sounds": ["beginning_sound"],
            "Picture and word matching": ["picture_word"],
            "Simple vocabulary": ["vocab_choice"],
            "Word recognition": ["word_find"],
            "Missing letters": ["alphabet_seq", "missing_letter"],
            "Rhyming words": ["rhyme"],
            "Pre-writing exercises": ["line_trace", "path_follow"],
        },
    },
    "Visual learning": {
        "emoji": "👀", "blurb": "Spotting, matching and puzzling with pictures",
        "topics": {
            "Find the matching picture": ["picture_match"],
            "Spot the difference": ["spot_diff"],
            "Complete the pattern": ["pattern_complete"],
            "Find the odd one out": ["odd_one_out"],
            "Picture sequencing": ["size_order"],
            "Maze activities": ["maze"],
            "Shape matching": ["shape_match"],
            "Sorting and classification": ["sort_count", "cut_paste"],
        },
    },
    "Fine motor skills": {
        "emoji": "✏️", "blurb": "Tracing, paths and pencil control",
        "topics": {
            "Trace lines": ["line_trace"],
            "Trace shapes": ["shape_trace"],
            "Trace letters": ["letter_trace"],
            "Trace numbers": ["number_trace"],
            "Follow simple paths": ["path_follow", "maze"],
            "Draw within boundaries": ["lane_draw"],
            "Cut and paste (with a grown-up)": ["cut_paste"],
        },
    },
    "Logic and problem solving": {
        "emoji": "🧩", "blurb": "Puzzles, clues and thinking skills",
        "topics": {
            "Simple puzzles": ["clue_match", "odd_one_out", "spot_diff"],
            "Sequence completion": ["number_pattern", "pattern_complete", "number_seq"],
            "Pattern recognition": ["pattern_complete"],
            "Matching clues": ["clue_match"],
            "Sorting challenges": ["sort_count"],
            "Basic reasoning tasks": ["more_less", "clue_match", "size_compare"],
        },
    },
    "Creativity": {
        "emoji": "🎨", "blurb": "Drawing, colouring and imagining",
        "topics": {
            "Draw and complete": ["draw_complete"],
            "Colour according to instructions": ["colour_by_rule"],
            "Finish the picture": ["finish_picture"],
            "Create a pattern": ["create_pattern"],
            "Draw a story ending": ["story_end"],
            "Creative number and letter activities": ["creative_numletter"],
        },
    },
}

# Limits per [age group][difficulty]. These keep every activity age-appropriate.
LIMITS = {
    "max_n": [[3, 4, 5], [5, 8, 10], [10, 15, 20]],            # biggest number used
    "sum_max": [[0, 0, 0], [3, 5, 8], [6, 10, 15]],              # biggest sum / start of subtraction
    "letters": [[5, 8, 12], [8, 13, 20], [13, 20, 26]],          # how many letters of the alphabet
    "maze": [[3, 4, 4], [4, 5, 6], [5, 6, 8]],                   # maze grid size
    "pairs": [[2, 3, 3], [3, 3, 4], [3, 4, 5]],                  # pairs to match
    "dots": [[5, 6, 8], [6, 10, 12], [10, 15, 20]],              # connect-the-dots points
    "choices": [[5, 6, 8], [5, 6, 8], [6, 8, 10]],               # items in "find and circle" rows
}


def limit(name, age, diff):
    return LIMITS[name][age][diff]


def kinds_for(category, topic, age, wtype=MIXED_TYPE):
    """All activity kinds that fit the chosen category/topic/type for this age group."""
    topics = CATEGORIES[category]["topics"]
    names = list(topics) if topic == MIXED_TOPIC else [topic]
    kinds = []
    for name in names:
        for kind in topics[name]:
            kind_type, min_age = KIND_INFO[kind]
            if min_age <= age and (wtype == MIXED_TYPE or kind_type == wtype) and kind not in kinds:
                kinds.append(kind)
    return kinds


def available_topics(category, age):
    return [t for t in CATEGORIES[category]["topics"] if kinds_for(category, t, age)]


def available_types(category, topic, age):
    kinds = kinds_for(category, topic, age)
    types = [t for t in WORKSHEET_TYPES if any(KIND_INFO[k][0] == t for k in kinds)]
    return [MIXED_TYPE] + types

