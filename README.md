# News Brief Generator

A beginner AI project that turns a full news article into a short, structured
brief (headline + summary + key points) using a fast LLM via the **Groq API**.

This matches the kind of project covered in beginner Deep Learning/AI
courses that teach: prompting techniques, extracting text from PDFs, and
calling the Groq API to build a real-world app.

## What it does

1. Takes an article as raw text, a `.txt` file, or a `.pdf` file.
2. If it's a PDF, extracts the text automatically (`pypdf`).
3. Sends the text to a Groq-hosted LLM with a prompt engineered to return:
   - `HEADLINE:` a short factual headline
   - `SUMMARY:` a neutral 3-5 sentence brief
   - `KEY POINTS:` 3-5 bullet takeaways
4. Prints the brief and (optionally) saves it to a file.

## Setup

```bash
pip install -r requirements.txt
```

Get a free API key at https://console.groq.com, then either:

```bash
export GROQ_API_KEY="gsk_xxxxxxxxxxxxxxxx"     # Mac/Linux
setx GROQ_API_KEY "gsk_xxxxxxxxxxxxxxxx"        # Windows
```

or copy `.env.example` to `.env` and paste your key inside it.

## Usage

```bash
# Interactive mode - just paste the article into the terminal
python news_brief_generator.py
# (Paste your article, then type END on its own line and press Enter.
#  On Windows you can also press Ctrl+Z then Enter; on Mac/Linux, Ctrl+D.)

# From raw text (single command-line argument)
python news_brief_generator.py --text "Paste your article here..."

# From a text file
python news_brief_generator.py --file sample_article.txt

# From a PDF
python news_brief_generator.py --file article.pdf

# Save the output, use a different model
python news_brief_generator.py --file sample_article.txt --output brief.txt --model llama-3.3-70b-versatile
```

## Example output

```
HEADLINE: Mumbai to Plant 50,000 Trees in Year-Long Green Drive

SUMMARY: Mumbai's civic body has launched a plan to plant 50,000 trees over
the next year, targeting suburbs with the least green cover. The program
pairs planting with a citizen-monitoring app and a three-year maintenance
budget to address the low survival rates of past drives. Saplings will be
planted ahead of next month's monsoon season for the best survival odds.

KEY POINTS:
- 50,000 trees to be planted across Mumbai suburbs over 12 months
- Focus on eastern suburb wards with lowest existing green cover
- New app lets residents track sapling health and request replacements
- Dedicated 3-year maintenance budget aims to fix past low survival rates
- Planting begins next month, timed before the monsoon
```

## Project structure

```
news_brief_generator/
├── news_brief_generator.py   # main script
├── requirements.txt
├── .env.example
├── sample_article.txt        # try it out immediately
└── README.md
```

## How it works (for learning)

- **Prompt engineering**: the system prompt sets the editor "persona" and
  ground rules (no invented facts); the user prompt enforces an exact output
  structure so the result is easy to parse or display.
- **PDF text extraction**: `pypdf.PdfReader` walks each page and pulls out
  its text layer (won't work on scanned/image-only PDFs without OCR).
- **Groq API**: uses the OpenAI-compatible `chat.completions.create` call
  under the hood, but runs on Groq's LPU hardware for very fast responses.
- **Token safety**: long articles are trimmed to a safe character budget
  before being sent to the model.

## Ideas to extend this project

- Add Hugging Face sentence embeddings to cluster multiple articles on the
  same topic before summarizing them together.
- Add a simple Streamlit front end so users can paste text/upload a PDF in
  a browser instead of the command line.
- Fetch live articles from a news API (e.g., NewsAPI) and batch-generate
  briefs for the day's top headlines.
