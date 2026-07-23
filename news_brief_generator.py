"""
News Brief Generator
=====================
A beginner-friendly AI project that turns long news articles into short,
readable briefs using the Groq API (fast LLM inference).

Features
--------
1. Accepts input from three sources:
   - Raw text pasted directly
   - A .txt file
   - A .pdf file (text is extracted automatically)
2. Sends the extracted article text to a Groq-hosted LLM with a carefully
   designed prompt that asks for:
   - A short punchy headline
   - A 3-5 sentence summary ("the brief")
   - 3-5 key bullet-point takeaways
3. Saves the generated brief to an output file and also prints it nicely
   to the terminal.

Setup
-----
1. pip install -r requirements.txt
2. Get a free API key from https://console.groq.com
3. Set it as an environment variable:
       export GROQ_API_KEY="gsk_xxxxxxxxxxxxxxxx"      (Mac/Linux)
       setx GROQ_API_KEY "gsk_xxxxxxxxxxxxxxxx"          (Windows)
   or create a .env file (see .env.example) in this folder.

Usage
-----
    python news_brief_generator.py --text "paste your article here..."
    python news_brief_generator.py --file article.txt
    python news_brief_generator.py --file article.pdf
    python news_brief_generator.py --file article.pdf --model llama-3.3-70b-versatile
    python news_brief_generator.py --file article.pdf --output brief.txt
"""

import argparse
import os
import sys
from pathlib import Path

# python-dotenv lets us load GROQ_API_KEY from a local .env file if present.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional; env vars can also be set system-wide

from groq import Groq

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None


DEFAULT_MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = """You are a professional news editor who writes crisp, \
neutral news briefs for busy readers. You never invent facts that are not \
present in the source article. If the article is too short or unclear to \
summarize meaningfully, say so honestly instead of making things up."""

USER_PROMPT_TEMPLATE = """Read the news article below and produce a news brief \
with exactly this structure:

HEADLINE: <a short, punchy, factual headline, max 12 words>

SUMMARY: <a neutral 3-5 sentence summary of the article, capturing the who, \
what, when, where, and why>

KEY POINTS:
- <key takeaway 1>
- <key takeaway 2>
- <key takeaway 3>
(add up to 5 points total, only if the article supports them)

Rules:
- Do not add opinions or information not present in the article.
- Keep the tone neutral and factual, like a wire-service news brief.
- If the article text seems incomplete or too short to summarize, say so \
under SUMMARY instead of guessing.

ARTICLE:
\"\"\"
{article}
\"\"\"
"""


def extract_text_from_pdf(path: str) -> str:
    """Extract all readable text from a PDF file."""
    if PdfReader is None:
        raise RuntimeError(
            "pypdf is not installed. Run: pip install pypdf"
        )
    reader = PdfReader(path)
    pages_text = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        pages_text.append(page_text)
    text = "\n".join(pages_text).strip()
    if not text:
        raise ValueError(
            "No extractable text found in the PDF. It may be a scanned "
            "image-only PDF that needs OCR."
        )
    return text


def read_multiline_input() -> str:
    """Let the user paste an article directly into the terminal.

    Reading stops when the user types a line containing only END and
    presses Enter, or when they signal end-of-input (Ctrl+Z then Enter
    on Windows, or Ctrl+D on Mac/Linux).
    """
    print("Paste your article below.")
    print("When you're done, type END on a new line and press Enter")
    print("(or press Ctrl+Z then Enter on Windows / Ctrl+D on Mac-Linux).\n")

    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == "END":
            break
        lines.append(line)

    return "\n".join(lines).strip()


def load_article_text(text_arg: str | None, file_arg: str | None) -> str:
    """Resolve the article text from --text, --file, or interactive paste."""
    if text_arg:
        return text_arg.strip()

    if file_arg:
        path = Path(file_arg)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_arg}")

        if path.suffix.lower() == ".pdf":
            return extract_text_from_pdf(str(path))
        else:
            return path.read_text(encoding="utf-8", errors="ignore").strip()

    # Neither --text nor --file was given: fall back to interactive paste.
    text = read_multiline_input()
    if not text:
        raise ValueError("No article text was entered.")
    return text


def generate_brief(article_text: str, model: str = DEFAULT_MODEL) -> str:
    """Call the Groq API to turn article text into a structured news brief."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GROQ_API_KEY is not set. Export it as an environment variable "
            "or add it to a .env file (see .env.example)."
        )

    client = Groq(api_key=api_key)

    # Very long articles are trimmed to keep the request within a safe
    # token budget for beginner-friendly usage.
    max_chars = 12000
    trimmed_text = article_text[:max_chars]

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": USER_PROMPT_TEMPLATE.format(article=trimmed_text),
            },
        ],
        temperature=0.3,
        max_tokens=500,
    )

    return response.choices[0].message.content.strip()


def main():
    parser = argparse.ArgumentParser(
        description="Generate a short news brief from a full article using the Groq API."
    )
    parser.add_argument("--text", type=str, help="Raw article text as a string.")
    parser.add_argument("--file", type=str, help="Path to a .txt or .pdf file containing the article.")
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL, help="Groq model to use.")
    parser.add_argument("--output", type=str, default=None, help="Path to save the generated brief.")

    args = parser.parse_args()

    try:
        article_text = load_article_text(args.text, args.file)
    except Exception as e:
        print(f"Error loading article: {e}", file=sys.stderr)
        sys.exit(1)

    if len(article_text.split()) < 20:
        print(
            "Warning: the article text looks very short. The brief may not "
            "be meaningful.",
            file=sys.stderr,
        )

    print("Generating news brief... please wait.\n")

    try:
        brief = generate_brief(article_text, model=args.model)
    except Exception as e:
        print(f"Error generating brief: {e}", file=sys.stderr)
        sys.exit(1)

    print("=" * 60)
    print(brief)
    print("=" * 60)

    if args.output:
        Path(args.output).write_text(brief, encoding="utf-8")
        print(f"\nBrief saved to: {args.output}")


if __name__ == "__main__":
    main()
