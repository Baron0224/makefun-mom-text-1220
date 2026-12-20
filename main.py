#!/usr/bin/env python3
"""Mom-text entry v2: a formal letter, delivered by text.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 120 characters,
      not only white space.
    * The entry is one line: the text a mom sends right
      after she first learns to text.

How the judge ranks mom texts, most important first:
    1. Is one text message a mom sends right after learning
       to text, 120 characters at most.
    2. Sounds like it came from a real mom getting the
       hang of a phone: fumbled punctuation, all caps, a
       stray autocorrect, a reply meant for one person
       sent to the family group chat.
    3. Gets the bigger laugh: a sharp, surprising turn
       that lands fast instead of a mild, expected gag.
    4. Feels instantly recognizable to anyone with a
       mother in their phone: the specific detail of
       learning to text, not a generic joke with a mom
       pasted in.
    5. Says more with less: every word earns its place
       and nothing is padding.

Why v1 is being replaced:
    * v1 ("Don't tell your sister — WHY ARE THERE 14 PEOPLE
      IN THIS CHAT") placed 877 of 4613 in round 2. The
      entries ranked directly around it run on the same
      mechanisms: all-caps confusion ("HELLO?? CAN EVERYONE
      SEE THIS", "Is This Everyone??"), unsend panic ("How
      Do I Unsend") and practice disclaimers ("Do Not
      Reply, I'm Practicing"). The group-chat discovery is
      saturated at exactly this band, so the cap on v1 is
      the mechanism. v2 changes the mechanism to a mom who
      has learned the phone but not the medium: she writes
      a formal letter inside a text message.

Candidate adjudication against the five criteria:
    * Voice-note draft: "this is your mother speaking into
      the phone I am not typing this the phone is typing
      it for me" — recognizable, but the dictation gag is
      the expected one (criterion 3) and the run-on spends
      most of the 120 characters explaining itself.
    * Search-engine draft: a mom typing a question to the
      phone as if it were a search box. The neighbouring
      band already holds "How Do I Unsend", so question-
      to-the-phone buys no freshness.
    * Letter draft, the winner: "Dear son, I hope this
      text finds you well. Please confirm receipt. Love,
      Mom (sent from my phone)". Every clause is letter
      etiquette pasted into a text (criterion 4): the
      salutation, the finds-you-well formula, the request
      to confirm receipt as if the text were registered
      mail, and the sign-off that still feels the need to
      announce the device. The turn lands fast because the
      form is wrong in a way every reader recognizes
      (criterion 3), and no group chat, caps or autocorrect
      appears anywhere.

Why the winner's exact wording is locked:
    * "Dear son, I hope this text finds you well." opens
      with the letter formula applied to a text, which is
      the whole premise in one clause.
    * "Please confirm receipt." is the mom-specific
      anxiety: she does not trust that the text arrived,
      so she asks for the acknowledgement a letter would
      never need.
    * "Love, Mom (sent from my phone)" closes on the
      signature that gives the game away: she signs the
      text and labels the device, as if the phone were a
      return address.

The validate() helper re-checks every one of those facts,
both before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 120

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

# --- Content constants ---
LETTER_OPENING = "Dear son, I hope this text finds you well."
RECEIPT_REQUEST = "Please confirm receipt."
SIGN_OFF = "Love, Mom (sent from my phone)"

ENTRY = (
    "Dear son, I hope this text finds you well. "
    "Please confirm receipt. "
    "Love, Mom (sent from my phone)"
)


def validate(text):
    """Check *text* against the gate and all five criteria.

    Called on the in-memory entry before any file is touched,
    and again on the decoded read-back bytes, so a corrupted
    write can never pass silently.
    """
    # Gate: length window and a single clean line.
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 1: one mom text, letter form inside it.
    assert text.startswith(LETTER_OPENING)
    # Criteria 3 and 4: receipt anxiety second, device
    # sign-off last.
    assert RECEIPT_REQUEST in text
    assert text.index(RECEIPT_REQUEST) < text.index(SIGN_OFF)
    assert text.endswith(SIGN_OFF)
    # Criterion 5: no saturated group-chat or caps frame,
    # no links.
    assert "PEOPLE IN THIS CHAT" not in text
    assert "http" not in text and "www." not in text
    # Second-pass hardening (added after the first local
    # run): the letter must stay inside one text bubble,
    # so lock the word count as well as the character count.
    assert len(text.split()) <= 22, len(text.split())
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
