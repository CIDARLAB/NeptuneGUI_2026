"""Build one plain-text instruction file per provider and language.

    python Prompt/build_single_file.py

Writes Prompt/<provider>/en2lfr_single_file.txt and en2mint_single_file.txt:
the provider's en2lfr_system.txt / en2mint_system.txt followed by the matching
syntax manual. Paste the whole file into a new chat (or upload it as .txt),
then the English brief. Used for the LLM_Assistance_Test runs, where every
provider gets the same delivery (no zip, no custom-instruction field).
Re-run after editing any *_system.txt or *_SYNTAX_MANUAL.txt.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
PROVIDERS = ["anthropic", "openai", "google_gemini", "deepseek", "alibaba_qwen"]
LANGS = [("LFR", "en2lfr_system.txt", "LFR_SYNTAX_MANUAL.txt"),
         ("MINT", "en2mint_system.txt", "MINT_SYNTAX_MANUAL.txt")]


def read(path):
    return path.read_text(encoding="utf-8").replace("\r\n", "\n").strip() + "\n"


def build(folder, lang, system_file, manual):
    return ("=== NEPTUNE INSTRUCTIONS: ENGLISH -> %s (read all of this before answering) ===\n\n" % lang
            + read(ROOT / folder / system_file)
            + "\n=== REFERENCE: %s ===\n\n" % manual + read(ROOT / manual)
            + "\n=== END OF INSTRUCTIONS ===\n"
            "Follow the instructions above for every device description I send in this chat. "
            "Reply with one ```%s code block only.\n" % lang.lower())


if __name__ == "__main__":
    for folder in PROVIDERS:
        for lang, system_file, manual in LANGS:
            out = ROOT / folder / ("en2%s_single_file.txt" % lang.lower())
            text = build(folder, lang, system_file, manual)
            out.write_text(text, encoding="utf-8", newline="\n")
            print("%s  %d chars" % (out.relative_to(ROOT), len(text)))
