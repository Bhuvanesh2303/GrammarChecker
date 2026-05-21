import spacy
from difflib import get_close_matches

# ── Optional spell-checker dependency ────────────────────────────────────────
try:
    from spellchecker import SpellChecker as PySpellChecker
    _spell = PySpellChecker()
    SPELLCHECK_AVAILABLE = True
except ImportError:
    SPELLCHECK_AVAILABLE = False

# Load spaCy English model
# Run once: python -m spacy download en_core_web_sm
nlp = spacy.load("en_core_web_sm")


# ─────────────────────────────────────────────────────────────────────────────
# COMMON MISSPELLINGS DICTIONARY (always-available fallback)
# ─────────────────────────────────────────────────────────────────────────────
COMMON_MISSPELLINGS: dict[str, str] = {
    # -ing typos (missing letters)
    "cleaing":   "cleaning",  "plaing":    "playing",
    "eatting":   "eating",    "runing":    "running",
    "swiming":   "swimming",  "drving":    "driving",
    "singng":    "singing",   "danceing":  "dancing",
    "waching":   "watching",  "wrting":    "writing",
    "readng":    "reading",   "workng":    "working",
    "studing":   "studying",  "prepering": "preparing",
    "cookng":    "cooking",   "bying":     "buying",
    "sleepng":   "sleeping",  "walkng":    "walking",
    "talkng":    "talking",   "listning":  "listening",
    "speeking":  "speaking",  "teching":   "teaching",
    "learing":   "learning",  "helpping":  "helping",
    "givng":     "giving",    "takng":     "taking",
    "makng":     "making",    "comng":     "coming",
    "goind":     "going",     "runing":    "running",
    # Classic spelling errors
    "recieve":   "receive",   "occured":   "occurred",
    "untill":    "until",     "beleive":   "believe",
    "freind":    "friend",    "goverment": "government",
    "wierd":     "weird",     "begining":  "beginning",
    "definately":"definitely","seperate":  "separate",
    "writting":  "writing",   "tommorrow": "tomorrow",
    "tommorow":  "tomorrow",  "tomorow":   "tomorrow",
    "alot":      "a lot",     "becuase":   "because",
    "dont":      "don't",     "cant":      "can't",
    "wont":      "won't",     "isnt":      "isn't",
    "doesnt":    "doesn't",   "didnt":     "didn't",
    "wasnt":     "wasn't",    "werent":    "weren't",
    "havent":    "haven't",   "hasnt":     "hasn't",
    "hadnt":     "hadn't",    "shouldnt":  "shouldn't",
    "couldnt":   "couldn't",  "wouldnt":   "wouldn't",
    "iam":       "I am",      "im":        "I'm",
    "shes":      "she's",     "hes":       "he's",
    "weve":      "we've",     "theyre":    "they're",
    "youre":     "you're",    "its":       "it's",
}


# ─────────────────────────────────────────────────────────────────────────────
# STEP 0: SPELLING CORRECTION
# ─────────────────────────────────────────────────────────────────────────────
def correct_spelling(sentence: str) -> tuple[str, list[dict]]:
    """
    Fix spelling mistakes in the sentence BEFORE spaCy analysis.

    Strategy (in order):
      1. Check custom COMMON_MISSPELLINGS dictionary
      2. If pyspellchecker is available, attempt auto-correction for unknowns
      3. Leave word unchanged if no correction found

    Returns:
      (corrected_sentence: str, spelling_errors: list[dict])
    """
    tokens = sentence.split()
    corrected_tokens: list[str] = []
    spelling_errors:  list[dict] = []

    for token in tokens:
        # Strip surrounding punctuation for lookup, remember punctuation
        stripped   = token.strip(".,!?;:'\"")
        lower      = stripped.lower()
        correction = None

        # 1. Custom dictionary (fastest, highest precision)
        if lower in COMMON_MISSPELLINGS:
            correction = COMMON_MISSPELLINGS[lower]

        # 2. pyspellchecker fallback for unknown words
        elif SPELLCHECK_AVAILABLE:
            unknown = _spell.unknown([lower])
            if unknown:
                candidate = _spell.correction(lower)
                if candidate and candidate != lower:
                    correction = candidate

        if correction:
            spelling_errors.append({
                "original":  stripped,
                "corrected": correction,
            })
            # Preserve original capitalisation (e.g. sentence-start capitals)
            if stripped and stripped[0].isupper():
                correction = correction[0].upper() + correction[1:]
            corrected_tokens.append(token.replace(stripped, correction))
        else:
            corrected_tokens.append(token)

    return " ".join(corrected_tokens), spelling_errors


# ─────────────────────────────────────────────────────────────────────────────
# STEP 1: TOKENIZATION
# ─────────────────────────────────────────────────────────────────────────────
def tokenize(sentence: str) -> list[dict]:
    """
    Split the sentence into individual word tokens.
    Returns a list of token dicts with text and index.
    """
    doc = nlp(sentence)
    return [{"text": token.text, "index": i} for i, token in enumerate(doc)]


# ─────────────────────────────────────────────────────────────────────────────
# STEP 2: POS TAGGING
# ─────────────────────────────────────────────────────────────────────────────
def pos_tag(sentence: str) -> list[dict]:
    """
    Assign Part-of-Speech (POS) tags to each token.
    Returns a list of dicts: {word, pos, tag, description}
    """
    doc = nlp(sentence)

    pos_descriptions = {
        "NOUN":  "Noun (person, place, thing)",
        "VERB":  "Verb (action or state)",
        "PRON":  "Pronoun (he, she, they...)",
        "ADJ":   "Adjective (describes noun)",
        "ADV":   "Adverb (describes verb)",
        "ADP":   "Preposition (in, on, at...)",
        "DET":   "Determiner (the, a, an...)",
        "PROPN": "Proper Noun (name of person/place)",
        "AUX":   "Auxiliary Verb (is, was, will...)",
        "CCONJ": "Coordinating Conjunction (and, but...)",
        "SCONJ": "Subordinating Conjunction (because...)",
        "PUNCT": "Punctuation",
        "NUM":   "Numeral",
        "PART":  "Particle (not, to...)",
    }

    result = []
    for token in doc:
        result.append({
            "word":        token.text,
            "pos":         token.pos_,
            "tag":         token.tag_,
            "description": pos_descriptions.get(token.pos_, token.pos_),
        })
    return result


# ─────────────────────────────────────────────────────────────────────────────
# STEP 3: DEPENDENCY PARSING
# ─────────────────────────────────────────────────────────────────────────────
def parse_dependencies(sentence: str) -> list[dict]:
    """
    Identify grammatical dependency relationships between words.
    """
    doc = nlp(sentence)

    dep_descriptions = {
        "ROOT":      "Root verb (main action)",
        "nsubj":     "Nominal subject",
        "dobj":      "Direct object",
        "iobj":      "Indirect object",
        "pobj":      "Object of preposition",
        "prep":      "Prepositional modifier",
        "amod":      "Adjectival modifier",
        "det":       "Determiner",
        "aux":       "Auxiliary verb",
        "advmod":    "Adverbial modifier",
        "punct":     "Punctuation",
        "compound":  "Compound word",
        "attr":      "Attribute",
        "ccomp":     "Clausal complement",
        "relcl":     "Relative clause",
        "mark":      "Marker",
        "nsubjpass": "Passive nominal subject",
        "auxpass":   "Passive auxiliary",
    }

    result = []
    for token in doc:
        result.append({
            "word":        token.text,
            "dep":         token.dep_,
            "head":        token.head.text,
            "description": dep_descriptions.get(token.dep_, token.dep_),
            "pos":         token.pos_,
            "children":    [child.text for child in token.children],
        })
    return result


# ─────────────────────────────────────────────────────────────────────────────
# STEP 4: GRAMMAR CHECKING
# ─────────────────────────────────────────────────────────────────────────────

# ── Shared verb vocabulary ────────────────────────────────────────────────────

# Base verb → 3rd-person singular present (for he/she/it)
IRREGULAR_3SG: dict[str, str] = {
    "go": "goes", "do": "does", "have": "has", "be": "is",
    "see": "sees", "say": "says", "get": "gets", "make": "makes",
    "know": "knows", "take": "takes", "come": "comes",
    "think": "thinks", "look": "looks", "want": "wants",
    "give": "gives", "use": "uses", "find": "finds",
    "tell": "tells", "ask": "asks", "seem": "seems",
    "feel": "feels", "try": "tries", "leave": "leaves",
    "call": "calls", "keep": "keeps", "let": "lets",
    "begin": "begins", "show": "shows", "hear": "hears",
    "play": "plays", "run": "runs", "move": "moves",
    "live": "lives", "eat": "eats", "write": "writes",
    "read": "reads", "sit": "sits", "stand": "stands",
    "talk": "talks", "bring": "brings", "catch": "catches",
    "clean": "cleans", "buy": "buys", "sell": "sells",
    "build": "builds", "send": "sends", "spend": "spends",
    "meet": "meets", "win": "wins", "lose": "loses",
    "break": "breaks", "drive": "drives", "fly": "flies",
    "sleep": "sleeps", "walk": "walks", "help": "helps",
    "learn": "learns", "teach": "teaches", "work": "works",
    "cook": "cooks", "dance": "dances", "sing": "sings",
    "swim": "swims", "watch": "watches", "listen": "listens",
    "speak": "speaks", "travel": "travels", "visit": "visits",
}

# Base verb → simple past tense
IRREGULAR_PAST: dict[str, str] = {
    "go": "went", "do": "did", "have": "had", "be": "was",
    "see": "saw", "say": "said", "get": "got", "make": "made",
    "know": "knew", "take": "took", "come": "came",
    "think": "thought", "look": "looked", "want": "wanted",
    "give": "gave", "use": "used", "find": "found",
    "tell": "told", "ask": "asked", "seem": "seemed",
    "feel": "felt", "try": "tried", "leave": "left",
    "call": "called", "keep": "kept", "let": "let",
    "begin": "began", "show": "showed", "hear": "heard",
    "play": "played", "run": "ran", "move": "moved",
    "live": "lived", "eat": "ate", "write": "wrote",
    "read": "read", "sit": "sat", "stand": "stood",
    "talk": "talked", "bring": "brought", "catch": "caught",
    "buy": "bought", "sell": "sold", "build": "built",
    "send": "sent", "spend": "spent", "meet": "met",
    "win": "won", "lose": "lost", "break": "broke",
    "drive": "drove", "fly": "flew", "sleep": "slept",
    "clean": "cleaned", "walk": "walked", "help": "helped",
    "learn": "learned", "teach": "taught", "work": "worked",
    "cook": "cooked", "dance": "danced", "sing": "sang",
    "swim": "swam", "watch": "watched", "listen": "listened",
    "speak": "spoke", "travel": "travelled", "visit": "visited",
}

# Present auxiliary 'be' forms (wrong in past and future tense sentences)
PRESENT_BE = {"is", "am", "are"}

# Subjects that use BASE verb form (not 3sg -s) in present tense
FIRST_SECOND_PLURAL = {"i", "we", "you", "they"}

# Subjects that use 3rd-person singular verb form
THIRD_SINGULAR = {"he", "she", "it"}


def _to_past(lemma: str) -> str:
    """Convert verb lemma to simple past tense."""
    lemma = lemma.lower()
    if lemma in IRREGULAR_PAST:
        return IRREGULAR_PAST[lemma]
    if lemma.endswith("e"):
        return lemma + "d"          # dance → danced
    # CVC doubling: stop → stopped
    if (len(lemma) >= 3
            and lemma[-1] not in "aeiou"
            and lemma[-2] in "aeiou"
            and lemma[-3] not in "aeiou"):
        return lemma + lemma[-1] + "ed"
    return lemma + "ed"             # walk → walked


def _to_base(lemma: str) -> str:
    """Return the base (infinitive) form of a verb (same as its lemma)."""
    return lemma.lower()


def _to_3sg(lemma: str) -> str:
    """Convert verb lemma to 3rd-person singular present form."""
    lemma = lemma.lower()
    if lemma in IRREGULAR_3SG:
        return IRREGULAR_3SG[lemma]
    if lemma.endswith(("s", "x", "z", "ch", "sh")):
        return lemma + "es"
    if lemma.endswith("y") and lemma[-2] not in "aeiou":
        return lemma[:-1] + "ies"
    return lemma + "s"


def check_grammar(sentence: str) -> dict:
    """
    Full grammar analysis pipeline with spelling correction.

    Priority order:
      0  Spelling correction (before any spaCy analysis)
      1  Time-context detection (past / present / future)
      2  Tense correction (future: add will+base; past: use simple past)
      3  Subject-verb agreement (present tense only)
      4  Missing article insertion (bare singular nouns → add 'the')

    Returns:
      {
        errors              : list of grammar error dicts
        spelling_corrections: list of spelling fix dicts
        corrected_sentence  : str
        tense_context       : "past" | "present" | "future"
        error_words         : list[str]
        correct_words       : list[str]
        has_errors          : bool
      }
    """
    # ── PRIORITY 0: Spelling correction ──────────────────────────────────────
    corrected_input, spelling_corrections = correct_spelling(sentence)

    # Re-parse with spaCy on the spelling-corrected sentence
    doc = nlp(corrected_input)

    errors         = []
    words          = [token.text for token in doc]
    corrected_words = list(words)   # modified in-place by grammar rules

    # Words to insert BEFORE a specific token index
    # e.g. insert_before[3] = ["will"] means insert "will" before token 3
    insert_before: dict[int, list[str]] = {}

    error_tokens = set()  # token indices with grammar errors

    # ── PRIORITY 1: Time-context detection ───────────────────────────────────
    PAST_KEYWORDS   = {"yesterday", "last", "ago", "earlier", "previously",
                       "before", "once", "formerly", "then"}
    FUTURE_KEYWORDS = {"tomorrow", "soon", "later", "tonight", "next",
                       "upcoming", "eventually"}

    tokens_lower = [t.text.lower() for t in doc]

    is_past_context   = any(w in PAST_KEYWORDS   for w in tokens_lower)
    is_future_context = any(w in FUTURE_KEYWORDS for w in tokens_lower)

    # Determine overall tense context (future takes priority over past
    # if somehow both appear — unlikely but safe)
    if is_future_context:
        tense_context = "future"
    elif is_past_context:
        tense_context = "past"
    else:
        tense_context = "present"

    # ── Locate key tokens ─────────────────────────────────────────────────────
    root_token    = next((t for t in doc if t.dep_ == "ROOT"), None)
    subject_token = None
    aux_be_token  = None

    if root_token is not None:
        # Nominal subject
        subject_token = next(
            (c for c in root_token.children if c.dep_ == "nsubj"), None
        )
        # Present auxiliary 'be' (is/am/are)
        aux_be_token = next(
            (c for c in root_token.children
             if c.dep_ == "aux" and c.text.lower() in PRESENT_BE),
            None,
        )

    subj_lower = subject_token.text.lower() if subject_token else ""

    # ── PRIORITY 2A: FUTURE tense correction ─────────────────────────────────
    if is_future_context and root_token is not None:
        already_has_will = any(
            t.text.lower() in ("will", "'ll") for t in doc
        )

        if not already_has_will:
            # Get the base form of the main verb
            base_form = _to_base(root_token.lemma_)

            # Remove present auxiliary 'is/am/are' if present
            if aux_be_token is not None:
                corrected_words[aux_be_token.i] = ""
                error_tokens.add(aux_be_token.i)
                errors.append({
                    "type":        "Incorrect Tense — Future Context Detected",
                    "error_word":  aux_be_token.text,
                    "suggestion":  "(removed)",
                    "explanation": (
                        f"'{aux_be_token.text}' is a present auxiliary. "
                        f"With a future time word, use 'will + verb' instead."
                    ),
                })

            # Replace main verb with its base form
            if corrected_words[root_token.i].lower() != base_form:
                error_tokens.add(root_token.i)
                errors.append({
                    "type":        "Incorrect Tense — Future Context Detected",
                    "error_word":  root_token.text,
                    "suggestion":  f"will {base_form}",
                    "explanation": (
                        f"The sentence contains a future time indicator. "
                        f"Use 'will {base_form}' (future tense) "
                        f"instead of '{root_token.text}'."
                    ),
                })
            corrected_words[root_token.i] = base_form

            # Insert 'will' before the verb
            insert_before.setdefault(root_token.i, []).insert(0, "will")

    # ── PRIORITY 2B: PAST tense correction ───────────────────────────────────
    elif is_past_context and root_token is not None:
        if root_token.tag_ == "VBG":        # -ing form → simple past
            past_form = _to_past(root_token.lemma_)

            if aux_be_token is not None:
                corrected_words[aux_be_token.i] = ""
                error_tokens.add(aux_be_token.i)
                errors.append({
                    "type":        "Incorrect Tense — Past Context Detected",
                    "error_word":  aux_be_token.text,
                    "suggestion":  "(removed)",
                    "explanation": (
                        f"'{aux_be_token.text}' is a present auxiliary. "
                        f"Since the sentence uses a past-time word, remove it."
                    ),
                })

            corrected_words[root_token.i] = past_form
            error_tokens.add(root_token.i)
            errors.append({
                "type":        "Incorrect Tense — Past Context Detected",
                "error_word":  root_token.text,
                "suggestion":  past_form,
                "explanation": (
                    f"Use simple past tense '{past_form}' instead of "
                    f"continuous '{root_token.text}'."
                ),
            })

        elif root_token.tag_ in ("VB", "VBZ", "VBP"):
            past_form = _to_past(root_token.lemma_)
            if corrected_words[root_token.i].lower() != past_form:
                corrected_words[root_token.i] = past_form
                error_tokens.add(root_token.i)
                errors.append({
                    "type":        "Incorrect Tense — Past Context Detected",
                    "error_word":  root_token.text,
                    "suggestion":  past_form,
                    "explanation": (
                        f"Use simple past tense '{past_form}' instead of "
                        f"'{root_token.text}'."
                    ),
                })

    # ── PRIORITY 3: Subject-Verb Agreement (present only) ────────────────────
    elif tense_context == "present" and root_token is not None:

        # Rule 3a: he/she/it → 3sg form
        if subj_lower in THIRD_SINGULAR:
            base_verb    = root_token.lemma_.lower()
            current_verb = root_token.text.lower()
            expected     = _to_3sg(base_verb)

            if current_verb != expected:
                corrected_words[root_token.i] = expected
                error_tokens.add(root_token.i)
                errors.append({
                    "type":        "Subject-Verb Agreement",
                    "error_word":  root_token.text,
                    "suggestion":  expected,
                    "explanation": (
                        f"With '{subject_token.text}' (3rd person singular), "
                        f"use '{expected}' instead of '{root_token.text}'."
                    ),
                })

        # Rule 3b: I/we/you/they → base verb form (no -s)
        elif subj_lower in FIRST_SECOND_PLURAL:
            base_verb    = root_token.lemma_.lower()
            current_verb = root_token.text.lower()

            if current_verb != base_verb and not current_verb.endswith("ing"):
                corrected_words[root_token.i] = base_verb
                error_tokens.add(root_token.i)
                errors.append({
                    "type":        "Subject-Verb Agreement",
                    "error_word":  root_token.text,
                    "suggestion":  base_verb,
                    "explanation": (
                        f"With '{subject_token.text}', use the base verb "
                        f"'{base_verb}' instead of '{root_token.text}'."
                    ),
                })

        # Rule 3c: -ing verb without auxiliary 'be' (e.g. "she running")
        if (root_token.tag_ == "VBG"
                and not any(c.dep_ == "aux" and c.lemma_ == "be"
                            for c in root_token.children)):
            # Choose correct 'be' auxiliary based on subject
            if subj_lower == "i":
                be_aux = "am"
            elif subj_lower in THIRD_SINGULAR:
                be_aux = "is"
            else:
                be_aux = "are"

            suggestion_verb = f"{be_aux} {root_token.text}"
            corrected_words[root_token.i] = root_token.text
            insert_before.setdefault(root_token.i, []).insert(0, be_aux)
            error_tokens.add(root_token.i)

            errors.append({
                "type":        "Continuous Tense — Missing Auxiliary",
                "error_word":  root_token.text,
                "suggestion":  suggestion_verb,
                "explanation": (
                    f"Continuous tense requires an auxiliary verb. "
                    f"Use '{suggestion_verb}' instead of just '{root_token.text}'."
                ),
            })

    # ── PRIORITY 4: Missing article insertion ('the') ─────────────────────────
    # Only run for FUTURE context sentences, and only for household/location nouns
    # where "the" is almost always required in natural English.
    # We intentionally keep this narrow to avoid false positives.
    #
    # Nouns that DO need "the" in simple future sentences (household/places):
    NEEDS_THE = {
        "house", "room", "kitchen", "bathroom", "bedroom", "garden",
        "office", "shop", "store", "market", "park", "gym", "library",
        "door", "window", "floor", "roof", "car", "bus", "train",
        "table", "chair", "bag", "box", "book", "phone", "laptop",
        "dish", "plate", "cup", "bottle", "key", "ball", "bike",
    }

    if is_future_context and root_token is not None:
        for token in doc:
            if (token.pos_ == "NOUN"
                    and token.tag_ == "NN"                                     # singular
                    and token.dep_ in ("dobj", "pobj", "attr", "xcomp")        # object role (incl. xcomp for "go to X")
                    and not any(c.dep_ == "det" for c in token.children)        # no determiner yet
                    and token.text.lower() in NEEDS_THE):                       # known countable noun

                insert_before.setdefault(token.i, []).append("the")

                errors.append({
                    "type":        "Missing Article",
                    "error_word":  token.text,
                    "suggestion":  f"the {token.text}",
                    "explanation": (
                        f"A definite article 'the' is needed before '{token.text}' "
                        f"for a natural, meaningful sentence."
                    ),
                })

    # ── Build the corrected sentence ──────────────────────────────────────────
    output_parts: list[str] = []
    for i, token in enumerate(doc):
        word = corrected_words[i]
        if word == "":          # token was removed (e.g. wrong auxiliary)
            continue
        # Prepend any inserted words (e.g. "will", "the")
        for prefix in insert_before.get(i, []):
            output_parts.append(prefix)
        output_parts.append(word)

    corrected_sentence = " ".join(output_parts)

    # Capitalise first character
    if corrected_sentence:
        corrected_sentence = (
            corrected_sentence[0].upper() + corrected_sentence[1:]
        )

    # Collect word-level lists for frontend highlighting
    error_words   = [words[i]           for i in sorted(error_tokens)]
    correct_words = [corrected_words[i] for i in sorted(error_tokens)]

    return {
        "errors":               errors,
        "spelling_corrections": spelling_corrections,
        "corrected_sentence":   corrected_sentence,
        "tense_context":        tense_context,
        "error_words":          error_words,
        "correct_words":        correct_words,
        "has_errors":           len(errors) > 0 or len(spelling_corrections) > 0,
    }


# ─────────────────────────────────────────────────────────────────────────────
# MAIN ANALYSIS FUNCTION — Called by the web server (main.py)
# ─────────────────────────────────────────────────────────────────────────────
def analyze(sentence: str) -> dict:
    """
    Run the full NLP pipeline on the input sentence.

    Spelling is corrected first; all downstream steps (tokenisation,
    POS tagging, dependency parsing) run on the corrected sentence
    so the UI displays clean, meaningful annotations.
    """
    # Correct spelling first so spaCy sees clean text
    corrected_input, _ = correct_spelling(sentence)
    
    # Generate displacy textbook-style SVG
    doc = nlp(corrected_input)
    displacy_svg = spacy.displacy.render(
        doc, 
        style="dep", 
        jupyter=False, 
        options={
            "distance": 110,
            "color": "#e2e8f0",
            "bg": "transparent",
            "font": "Inter, sans-serif",
            "add_lemma": False,
            "compact": False
        }
    )

    return {
        "tokens":       tokenize(corrected_input),
        "pos_tags":     pos_tag(corrected_input),
        "dependencies": parse_dependencies(corrected_input),
        "grammar":      check_grammar(sentence),   # full pipeline internally
        "displacy_svg": displacy_svg,
    }
