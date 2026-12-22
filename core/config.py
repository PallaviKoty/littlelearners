"""Feature switches. The first version is free; premium ideas are listed here, switched off.

To add a premium feature later: put its name in PREMIUM_FEATURES, check `is_enabled("name")` where it
is used, and decide how a user "unlocks" it. No prices or payment code live in this project.
"""

FREE_ACTIVITY_COUNTS = [5, 20, 30, 50]
FREE_DOWNLOAD_COUNT = 5          # worksheets this size download free; larger ones are paid

PREMIUM_FEATURES = {
    "worksheet_packs": False,       # several worksheets in one download
    "themed_bundles": False,        # premium themed collections
    "saved_collections": False,     # saving worksheets to an account
    "classroom_packs": False,       # teacher packs
    "learning_plans": False,        # custom weekly plans
    "premium_artwork": False,       # extra illustration sets
}


def is_enabled(feature: str) -> bool:
    return bool(PREMIUM_FEATURES.get(feature, False))
