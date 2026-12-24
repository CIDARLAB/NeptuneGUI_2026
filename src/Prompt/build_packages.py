"""Build one prompt package (zip) per LLM provider.

    python Prompt/build_packages.py

Sources (edit these, then re-run):
    Prompt/<provider>/en2lfr_system.txt   English -> LFR rules
    Prompt/<provider>/en2mint_system.txt  English -> MINT rules
    Prompt/<provider>/lfr2en_system.txt   LFR -> English rules
    Prompt/LFR_SYNTAX_MANUAL.txt, Prompt/MINT_SYNTAX_MANUAL.txt

Output: Prompt/packages/Neptune_prompt_<provider>.zip containing
    Neptune_prompt_<provider>/README.txt
    Neptune_prompt_<provider>/en2lfr.txt    rules + LFR manual
    Neptune_prompt_<provider>/en2mint.txt   rules + MINT manual
    Neptune_prompt_<provider>/lfr2en.txt    rules + LFR manual
Each .txt is self-contained, so it can also be pasted into a chat on its own.
Zip entries carry a fixed timestamp, so an unchanged source gives a
byte-identical zip (no noise in git).
"""
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "packages"
PROVIDERS = {
    "anthropic": "Claude",
    "openai": "ChatGPT",
    "google_gemini": "Gemini",
    "deepseek": "DeepSeek",
    "alibaba_qwen": "Qwen",
}
TASKS = [  # file in package, source, manual, what the user asks for, code fence
    ("en2lfr.txt", "en2lfr_system.txt", "LFR_SYNTAX_MANUAL.txt",
     "ENGLISH -> LFR", "the user describes a device and asks for LFR code", "lfr"),
    ("en2mint.txt", "en2mint_system.txt", "MINT_SYNTAX_MANUAL.txt",
     "ENGLISH -> MINT", "the user describes a device and asks for MINT code", "mint"),
    ("lfr2en.txt", "lfr2en_system.txt", "LFR_SYNTAX_MANUAL.txt",
     "LFR -> ENGLISH", "the user pastes LFR code and asks what it does", None),
]
FIXED_TIME = (2026, 1, 1, 0, 0, 0)


def read(path):
    return path.read_text(encoding="utf-8").replace("\r\n", "\n").strip() + "\n"


def task_file(folder, src, manual, title, when, fence):
    tail = ("Reply with one ```%s code block only.\n" % fence) if fence else ""
    return ("=== NEPTUNE INSTRUCTIONS: %s ===\n"
            "Use these instructions when %s.\n\n" % (title, when)
            + read(ROOT / folder / src)
            + "\n=== REFERENCE: %s ===\n\n" % manual + read(ROOT / manual)
            + "\n=== END OF INSTRUCTIONS ===\n" + tail)


def readme(label):
    return f"""Neptune prompt package for {label}

Three instruction files. Each one is complete on its own:
  en2lfr.txt   English device description -> LFR code
  en2mint.txt  English device description -> MINT netlist
  lfr2en.txt   LFR code -> plain-English explanation

How to use
  1. Start a new chat.
  2. Either upload this zip (or the one .txt you need), or paste the full
     text of that .txt into the chat.
  3. In the same message, describe your device in plain English and say
     which language you want ("Write LFR code for this device." or
     "Write MINT code for this device."). For lfr2en, paste your LFR code.
  4. Copy the returned code block into Neptune (GUI Editor, or a .lfr /
     .mint file) and compile.

For the model: follow en2lfr.txt when the user asks for LFR, en2mint.txt
when the user asks for MINT, and lfr2en.txt when the user gives LFR code
to explain. Do not mix the rules of different files.

Source: Neptune_2026/Prompt (rebuilt by build_packages.py).
"""


def main():
    OUT.mkdir(exist_ok=True)
    for folder, label in PROVIDERS.items():
        name = f"Neptune_prompt_{folder}"
        members = [("README.txt", readme(label))]
        members += [(out, task_file(folder, src, man, title, when, fence))
                    for out, src, man, title, when, fence in TASKS]
        path = OUT / f"{name}.zip"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
            for member, text in members:
                info = zipfile.ZipInfo(f"{name}/{member}", date_time=FIXED_TIME)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                zf.writestr(info, text.encode("utf-8"))
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
