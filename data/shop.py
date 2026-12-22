"""Printable packs sold on Payhip. Fill in each pack's `url` with its Payhip link.

Prices here are only text for visitors; the real price is set in Payhip. An empty url shows "Coming soon".
"""

# Custom worksheet download, one Payhip product per activity count (fill in each `url`).
CUSTOM_DOWNLOADS = {
    5: {"price": "S$2", "url": "https://payhip.com/b/Q1YtZ"},
    10: {"price": "S$3.50", "url": "https://payhip.com/b/7EwWe"},
    15: {"price": "S$5", "url": "https://payhip.com/b/Wd3F8"},
    20: {"price": "S$6", "url": "https://payhip.com/b/2lchH"},
}

PACKS = [
    {
        "title": "Numeracy Starter Pack",
        "description": "Ready-made counting, number and shape worksheets with answer keys. Print and play.",
        "price": "S$5",
        "url": "https://payhip.com/b/9zawI",
    },
    {
        "title": "Letters & Early Literacy Pack",
        "description": "Alphabet, tracing, beginning sounds and first words, designed for ages 3-6.",
        "price": "S$5",
        "url": "https://payhip.com/b/o8YS7",
    },
    {
        "title": "Complete Worksheet Bundle",
        "description": "All our themed printable worksheet packs together, at the best value.",
        "price": "S$9",
        "url": "https://payhip.com/b/1YmLP",
    },
]
