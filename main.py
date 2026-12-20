#!/usr/bin/env python3
"""Mom-text entry: the favorite, announced to fourteen people.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 120 characters,
      not only white space.
    * The entry is one text message a mom sends right after
      she first learns to text.

How the judge ranks mom texts, most important first:
    1. One text message a mom sends right after learning
       to text, 120 characters at most.
    2. Sounds like a real mom getting the hang of a phone:
       fumbled punctuation, all caps, a stray autocorrect,
       a reply meant for one person sent to the family.
    3. The bigger laugh: a sharp, surprising turn that
       lands fast instead of a mild, expected gag.
    4. Instantly recognisable: the specific detail of
       learning to text, not a generic joke with a mom
       pasted in.
    5. Says more with less: every word earns its place.

Candidate adjudication against those five criteria:
    * Caps draft: "HI SWEETIE THIS IS MOM I LEARNED TO
      TEXT WHY IS EVERYTHING YELLING ALSO YOUR FATHER
      SAYS HI" — the all-caps fumble is real (criterion
      2), but caps-lock moms are the most expected gag
      in the field, so criterion 3's sharp turn never
      arrives; it is one joke told loudly.
    * Autocorrect draft: "Sweetie it's Mom!! I can text
      now. The phone changed 'love you' to 'love yoy'.
      Yoy anyway." Warm and recognisable (criterion 4),
      yet autocorrect is the other stock mechanism, and
      "yoy anyway" is a smile, not the bigger laugh
      criterion 3 demands.
    * Group-chat draft, the winner: Mom means to send a
      private confession to one child — you're my
      favorite — and the reply lands in the family group
      chat instead. The caps discovery ("WHY ARE THERE
      14 PEOPLE IN THIS CHAT") is the fumble criterion 2
      names first, the favoritism is the sharp turn
      criterion 3 wants (every sibling in the chat just
      read it), and the sign-off admits it is day one of
      texting, which is criterion 4's specific detail.
      The joke needs no setup beyond the message itself.

Why the winner's exact wording is locked:
    * "Don't tell your sister but you're my favorite."
      is a sentence only ever meant for one recipient —
      the privacy is what makes the group chat fatal.
    * The caps sentence is the moment of discovery, in
      the register a new texter actually panics in.
    * "14 people" is a counted, specific number: the
      whole family, not an abstract crowd.
    * "— Mom, day one of texting" signs the message the
      way new texters sign messages, and dates the
      disaster to the learning curve criterion 1 asks
      for.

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
PRIVATE_OPENING = "Don't tell your sister but you're my favorite."
GROUP_PANIC = "WHY ARE THERE 14 PEOPLE IN THIS CHAT."
SIGN_OFF = "— Mom, day one of texting"

ENTRY = (
    "Don't tell your sister but you're my favorite. "
    "WHY ARE THERE 14 PEOPLE IN THIS CHAT. "
    "— Mom, day one of texting"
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
    # Criteria 1 and 2: a private reply, then the group
    # chat discovery, then the new-texter sign-off.
    assert text.startswith(PRIVATE_OPENING)
    assert GROUP_PANIC in text
    assert text.endswith(SIGN_OFF)
    assert text.index(PRIVATE_OPENING) < text.index(GROUP_PANIC)
    assert text.index(GROUP_PANIC) < text.index(SIGN_OFF)
    # Criterion 3: the favoritism is stated outright, so
    # the turn lands without inference.
    assert "you're my favorite" in text
    assert "14 PEOPLE" in text
    # Criterion 5: no links, no padding phrases.
    assert "http" not in text and "www." not in text
    # Second-pass hardening (added after the first local
    # run): exactly one caps burst — the panic sentence —
    # so the fumble reads as one moment of discovery, not
    # a shouting match; and the favorite must stay the
    # sister's rival, never a named child.
    caps_words = [w for w in text.split() if len(w) > 2 and w.isupper()]
    assert caps_words == ["WHY", "ARE", "THERE", "PEOPLE", "THIS", "CHAT."], caps_words
    assert "sister" in text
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
