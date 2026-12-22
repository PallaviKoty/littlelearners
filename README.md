# Little Steps Studio - Personalised Preschool Worksheet Generator

*Little learners. Big discoveries.*

Create printable, age-appropriate worksheets for children aged 3-6. Choose an age, topic and theme, preview
the worksheet, then download a PDF (with an optional answer key). Everything runs on your own computer: no
paid services, no sign-up, no data sent anywhere.

## Run it (Windows, PyCharm)

1. Open the `littlelearners` folder in PyCharm (it uses the `.venv` inside this folder).
2. Open the PyCharm **Terminal** and run:

   ```
   .venv\Scripts\python -m streamlit run app.py
   ```

3. Your browser opens the app (usually http://localhost:8501).

First time on a new computer? Create the environment first:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

## Run the tests

```
.venv\Scripts\python -m pytest -q
```

The tests generate worksheets for every category, age group, difficulty, theme and paper size, check every
answer (sums, counts, matches, mazes, rhymes...), check that nothing overflows its box, and check the PDFs
(page size, page count, answer key on separate pages) plus the app's main flow.
For the optional picture check: `pip install -r requirements-dev.txt`.

## What's inside

| Folder / file | What it does |
|---|---|
| `app.py` | The website: home, create form, preview |
| `components/` | Form, preview and navigation pieces |
| `core/drawing.py` | Vector drawing toolkit, 27 original icons and 9 shapes |
| `core/templates_*.py` | The activity builders (one function per activity type) |
| `core/worksheet_templates.py` | List of all builders |
| `core/worksheet_generator.py` | Picks activities, avoids repeats, makes the title |
| `core/worksheet_validator.py` | Checks answers and age limits for every activity |
| `core/pdf_generator.py` | Page layout, PDF and the matching on-screen preview |
| `core/config.py` | Switches for future premium features (all off, no prices) |
| `data/activity_library.py` | Categories, topics, themes and age/difficulty limits |
| `data/questions.py` | Word lists, clues and creative prompts |
| `.streamlit/config.toml` and `assets/css/style.css` | Widget theme, homepage call to action, and responsive layouts |
| `assets/images/` | Local cartoon artwork for the app and Shop (not used in the PDFs) |

The preview and the PDF come from the same drawing, so what you see is what prints.
"Generate another" uses a new random seed; the same seed always gives the same worksheet.

## Add a new activity

1. Write a function `my_activity(ctx)` in one of the `core/templates_*.py` files. Return `act(kind, prompt,
   body_height, draw, answer_text_or_None, signature, **data)`. Copy a similar existing one.
2. Register it in `BUILDERS` (`core/worksheet_templates.py`).
3. Add it to `KIND_INFO` (worksheet type and youngest age) and to a topic in `CATEGORIES`
   (`data/activity_library.py`).
4. Add a check for it in `core/worksheet_validator.py`, then run the tests.

Add a theme by adding an entry to `THEMES`. Change difficulty ranges in `LIMITS`.
Only use the built-in fonts and plain characters (no emoji) inside the PDF drawings.

## Design decisions

- **Streamlit + ReportLab**: pure Python, no database, no paid API, quick to run locally.
- **Vector art made in code**: original artwork, no copyright worries, crisp at any print size.
- **Child data**: only an optional first name, used only on the worksheet. Nothing is stored or sent.
- **Avoided AGPL libraries** (such as PyMuPDF) to keep commercial use simple.

## Selling on Payhip

Previewing worksheets is free. Printable packs are listed on the **Shop** page (fixed products, link buttons).

A custom worksheet with 5 activities downloads free. Larger ones are paid: S$3.50 / 5 / 6 for 20 / 30 / 50 activities. Each tier is a Payhip
product with **license keys** enabled. The buyer pays, receives a key by email, pastes it in the app, and the app
verifies it with Payhip before enabling the PDF download.

1. In Payhip create 3 digital products (one per tier), turn on "Generate license keys", copy each public link into
   `CUSTOM_DOWNLOADS` in `data/shop.py`, and each product's secret key (Product -> Edit -> License keys) into
   `.streamlit/secrets.toml` (git-ignored):

       [payhip_secrets]
       20 = "..."
       30 = "..."
       50 = "..."

   On Streamlit Community Cloud paste the same text into the app's Secrets settings.
2. Pack products: create each in Payhip, then fill in `url` (and `price`, `title`, `description`) in `PACKS`.
   A pack with an empty `url` shows "Coming soon".
3. Add more packs by adding another entry to `PACKS`.
## Putting it online later (deployment guide)

1. Put the project in a GitHub repository (the `.gitignore` already excludes `.venv`).
2. Easiest: Streamlit Community Cloud. Choose `app.py` as the main file; it installs `requirements.txt`.
   Alternatives: any host that runs Python (Render, Railway, a small VPS, Docker).
3. **Before selling anything**, read the hosting provider's current terms. Free tiers may not allow commercial
   use. Also check that your name, privacy page and terms are in place.
4. Payments, accounts and premium bundles are not built yet. Plan: add checks with
   `core.config.is_enabled("feature")` where a premium feature would apply, and add a storefront or payment
   provider later. No prices are hard-coded.

## Known limits of version 1

- Pages can have some white space at the bottom when the next activity does not fit.
- Cut-and-paste sheets are designed for supervised scissor use.
- Content is English only. Illustrations are simple icons.
- Not a diagnostic tool: worksheets are for playful early learning only.

> These activities are intended for playful early learning. Every child develops at their own pace. Please
> adapt activities to your child's needs.
