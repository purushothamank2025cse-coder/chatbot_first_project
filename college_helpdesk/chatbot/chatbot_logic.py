"""
chatbot_logic.py
─────────────────
Keyword-based chatbot engine.

How it works:
  1. Normalise user input (lowercase, remove punctuation, tokenise).
  2. For each FAQ, count how many of its keywords appear in the user tokens.
  3. Return the FAQ with the highest score (must be ≥ 1).
  4. If no FAQ matches → save as UnansweredQuery and return a fallback message.
"""

import re
from .models import FAQ, UnansweredQuery


# ─── Optional: NLTK stopwords (gracefully disabled if not downloaded) ─────────
try:
    from nltk.corpus import stopwords
    STOPWORDS = set(stopwords.words("english"))
except Exception:
    STOPWORDS = {"a", "an", "the", "is", "are", "was", "were", "do", "does",
                 "can", "could", "would", "should", "what", "where", "when",
                 "how", "tell", "me", "please", "i", "my", "about"}


def _tokenise(text: str) -> list[str]:
    """Lowercase → remove punctuation → split → remove stopwords."""
    text   = text.lower()
    text   = re.sub(r"[^a-z0-9\s]", " ", text)
    tokens = text.split()
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]


def get_response(user_input: str) -> dict:
    """
    Main entry point.
    Returns {"answer": str, "matched": bool, "faq_id": str|None}
    """
    tokens = _tokenise(user_input)

    if not tokens:
        return {
            "answer":  "Please type a valid question.",
            "matched": False,
            "faq_id":  None,
        }

    best_faq   = None
    best_score = 0

    for faq in FAQ.objects:
        faq_keywords = [kw.lower() for kw in faq.keywords]
        # Also tokenise the question itself as additional keywords
        question_tokens = _tokenise(faq.question)
        all_keywords    = set(faq_keywords + question_tokens)

        score = sum(1 for token in tokens if token in all_keywords)

        if score > best_score:
            best_score = score
            best_faq   = faq

    if best_faq and best_score >= 1:
        return {
            "answer":  best_faq.answer,
            "matched": True,
            "faq_id":  str(best_faq.pk),
        }

    # No match — save unanswered query
    UnansweredQuery(query_text=user_input).save()

    return {
        "answer":  (
            "Sorry, I don't have an answer for that right now. "
            "Your question has been recorded and our team will get back to you soon! 📝"
        ),
        "matched": False,
        "faq_id":  None,
    }
