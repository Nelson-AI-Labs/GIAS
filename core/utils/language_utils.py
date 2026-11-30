# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The GIAS Authors

"""
Language Detection and Translation Utilities

Provides language detection and English translation for research documents.
Used by extraction pipelines to handle non-English PDFs.

Dependencies:
    pip install langdetect deep-translator
"""

import re
from collections import Counter
from typing import Dict, Any

# Language code to human-readable name mapping (covers most scientific literature languages)
LANGUAGE_NAMES = {
    "af": "Afrikaans", "ar": "Arabic", "bg": "Bulgarian", "bn": "Bengali",
    "ca": "Catalan", "cs": "Czech", "cy": "Welsh", "da": "Danish",
    "de": "German", "el": "Greek", "en": "English", "es": "Spanish",
    "et": "Estonian", "fa": "Persian", "fi": "Finnish", "fr": "French",
    "gu": "Gujarati", "he": "Hebrew", "hi": "Hindi", "hr": "Croatian",
    "hu": "Hungarian", "id": "Indonesian", "it": "Italian", "ja": "Japanese",
    "kn": "Kannada", "ko": "Korean", "lt": "Lithuanian", "lv": "Latvian",
    "mk": "Macedonian", "ml": "Malayalam", "mr": "Marathi", "ne": "Nepali",
    "nl": "Dutch", "no": "Norwegian", "pa": "Punjabi", "pl": "Polish",
    "pt": "Portuguese", "ro": "Romanian", "ru": "Russian", "sk": "Slovak",
    "sl": "Slovenian", "so": "Somali", "sq": "Albanian", "sv": "Swedish",
    "sw": "Swahili", "ta": "Tamil", "te": "Telugu", "th": "Thai",
    "tl": "Filipino", "tr": "Turkish", "uk": "Ukrainian", "ur": "Urdu",
    "vi": "Vietnamese", "zh-cn": "Chinese (Simplified)", "zh-tw": "Chinese (Traditional)",
}

# Characters per chunk for translation.
# Google's free endpoint is unreliable above ~3000 chars, especially for CJK scripts.
_CHUNK_SIZE = 2500


# --- Document language detection -------------------------------------------
# A paper is judged on its body, not on whatever lands in a sample (#84):
# title pages (author names, affiliations) and Latin names made English papers
# read as Italian, and langdetect has no Latin profile, so Latin always lands
# on Italian or another Romance language.
_WINDOW = 600              # characters per detection window
_MAX_WINDOWS = 9           # windows spread evenly over the body
_MIN_PROB = 0.8            # a window only votes when langdetect is this sure
_SHORT_MIN_PROB = 0.5      # short texts (one window) keep the old threshold
_NON_ENGLISH_SHARE = 0.6   # share of voting windows needed to call a text non-English
_LONG_TEXT = 6000          # above this, skip the front matter …
_FRONT_MATTER_SHARE = 0.1  # … i.e. the first 10 % (title, authors, affiliations)

# Words that start English sentences and must not be read as a genus.
_NOT_A_GENUS = (
    "The|This|These|That|Those|There|Their|They|Then|Thus|Both|Each|Such|Some|Most|"
    "Many|Other|Our|Its|Into|From|With|Within|Without|Among|After|Before|During|"
    "When|Where|While|Which|What|However|Although|Since|Table|Figure|Fig|Section"
)
# "P. clarkii", "D. polymorpha"
_ABBREV_BINOMIAL = re.compile(r"\b[A-Z]\.\s?[a-z]{3,}\b")
# "Procambarus clarkii", "Dreissena (Pontodreissena) bugensis": Latin epithet endings only,
# so ordinary English word pairs are left alone.
_BINOMIAL = re.compile(
    rf"\b(?!(?:{_NOT_A_GENUS})\b)[A-Z][a-z]{{2,}}\s(?:\([A-Z][a-z]+\)\s)?"
    r"[a-z]{3,}(?:ii|ae|us|um|is|ensis|oides|atus|ata|icus|ica|anus|ana|inus|ina|i)\b"
)


def _strip_for_detection(text: str) -> str:
    """Remove what is not prose in the document's own language."""
    text = re.sub(r'^##\s+Page\s+\d+\s*$', '', text, flags=re.MULTILINE)  # page markers
    text = re.sub(r'^#\s+.+$', '', text, flags=re.MULTILINE)                  # title line
    text = _ABBREV_BINOMIAL.sub(' ', text)
    text = _BINOMIAL.sub(' ', text)
    return re.sub(r'[ \t]+', ' ', text).strip()


def _windows(text: str) -> list:
    if len(text) > _LONG_TEXT:
        text = text[int(len(text) * _FRONT_MATTER_SHARE):]
    n = min(_MAX_WINDOWS, max(1, len(text) // _WINDOW))
    step = len(text) / n
    return [text[int(i * step): int(i * step) + _WINDOW] for i in range(n)]


def _result(code: str, confidence: float, failed: bool = False) -> Dict[str, Any]:
    return {
        "language_code": code,
        "language_name": LANGUAGE_NAMES.get(code, code.upper()),
        "confidence": round(confidence, 3),
        "is_english": code == "en",
        "detection_failed": failed,
    }


def detect_language(text: str) -> Dict[str, Any]:
    """
    Detect the language of a text: a whole paper or a short field value.

    Page markers, the title line and Latin binomials are removed first. Long
    texts skip their front matter and are split into up to _MAX_WINDOWS
    windows across the body; each confident window votes, and the text is
    non-English only when at least _NON_ENGLISH_SHARE of the votes agree.
    Bilingual papers (English abstract, Korean body) still come out Korean
    because the body windows outvote the abstract.

    Returns:
        Dict with:
            - language_code: ISO 639-1 code (e.g., "ko", "fr")
            - language_name: Human-readable name (e.g., "Korean", "French")
            - confidence: mean probability of the winning language's votes, 0.0-1.0
            - is_english: True if detected as English
            - detection_failed: True if detection could not be performed
    """
    try:
        from langdetect import detect_langs
        from langdetect import DetectorFactory

        DetectorFactory.seed = 42  # deterministic

        clean_text = _strip_for_detection(text)
        if len(clean_text) < 20:
            return _result("en", 0.0, failed=True)

        windows = [w for w in _windows(clean_text) if len(w.strip()) >= 20]
        min_prob = _MIN_PROB if len(windows) > 1 else _SHORT_MIN_PROB
        votes = []
        for w in windows:
            top = detect_langs(w)[0]
            if top.prob >= min_prob:
                votes.append((top.lang, top.prob))
        if not votes:
            return _result("en", 0.0)

        non_english = [v for v in votes if v[0] != "en"]
        if len(non_english) / len(votes) >= _NON_ENGLISH_SHARE:
            counts = Counter(lang for lang, _ in non_english)
            code = counts.most_common(1)[0][0]
        else:
            code = "en"
        probs = [prob for lang, prob in votes if lang == code]
        return _result(code, sum(probs) / len(probs))

    except Exception as e:
        print(f"[LanguageUtils] Detection failed: {e}")
        return _result("en", 0.0, failed=True)


def translate_to_english(text: str, source_language: str) -> Dict[str, Any]:
    """
    Translate text to English using Google Translate (via deep-translator).

    Chunks the text to handle documents exceeding the per-request character limit.
    On failure, returns the original text so extraction can still proceed
    (degraded quality, but not a hard failure).

    Args:
        text: Full text to translate
        source_language: ISO 639-1 language code (e.g., "ko", "fr")

    Returns:
        Dict with:
            - translated_text: English text (original text if translation failed)
            - translation_note: Human-readable note for the report/UI
            - success: True if translation succeeded
            - error_message: Description of failure if success=False
    """
    try:
        from deep_translator import GoogleTranslator

        language_name = LANGUAGE_NAMES.get(source_language, source_language.upper())

        # Split into chunks to stay within Google Translate's per-request limit
        chunks = _split_into_chunks(text, _CHUNK_SIZE)
        translated_chunks = []

        import time
        from langdetect import detect

        translator = GoogleTranslator(source=source_language, target="en")

        for i, chunk in enumerate(chunks):
            if not chunk.strip():
                translated_chunks.append(chunk)
                continue

            # Skip chunks already in English — bilingual documents often mix languages
            try:
                chunk_lang = detect(chunk[:500])
                if chunk_lang == "en":
                    translated_chunks.append(chunk)
                    continue
            except Exception:
                pass  # If detection fails, proceed with translation

            # Retry up to 3 times with backoff — Google's free endpoint rate-limits rapid requests
            for attempt in range(3):
                try:
                    translated_chunk = translator.translate(chunk)
                    translated_chunks.append(translated_chunk or chunk)
                    break
                except Exception as chunk_err:
                    if attempt < 2:
                        wait = 2 + attempt  # 2s, 3s
                        print(f"[LanguageUtils] Chunk {i+1} attempt {attempt+1} failed, retrying in {wait}s: {chunk_err}")
                        time.sleep(wait)
                    else:
                        raise  # Re-raise on final attempt

            # Pause between translated chunks to avoid rate limiting
            if i < len(chunks) - 1:
                time.sleep(1.0)

        translated_text = "\n".join(translated_chunks)

        print(f"[LanguageUtils] Translated {len(chunks)} chunk(s) from {language_name} to English")

        return {
            "translated_text": translated_text,
            "translation_note": f"Translated from {language_name}",
            "success": True,
            "error_message": None
        }

    except Exception as e:
        language_name = LANGUAGE_NAMES.get(source_language, source_language.upper())
        print(f"[LanguageUtils] Translation from {language_name} failed: {e}. Proceeding with original text.")

        return {
            "translated_text": text,
            "translation_note": f"Translation from {language_name} attempted but failed — extracted from original",
            "success": False,
            "error_message": str(e)
        }


def _split_into_chunks(text: str, chunk_size: int) -> list:
    """
    Split text into chunks of at most chunk_size characters, breaking on newlines
    where possible to avoid cutting mid-sentence.
    """
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    while text:
        if len(text) <= chunk_size:
            chunks.append(text)
            break

        # Find the last newline within the chunk window
        split_at = text.rfind('\n', 0, chunk_size)
        if split_at == -1:
            # No newline found — hard cut at chunk_size
            split_at = chunk_size

        chunks.append(text[:split_at])
        text = text[split_at:].lstrip('\n')

    return chunks
