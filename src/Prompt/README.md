# Neptune prompt packages

Use these packages with **your own LLM account** (ChatGPT, Claude, Gemini, Qwen, DeepSeek) to draft LFR or MINT from a plain-English device description, or to explain LFR in English. Neptune does not host or need your API key.

## Download

One zip per provider in [`packages/`](packages/) (or **Editor → LLM prompts → Export prompt package** in Neptune GUI):

| LLM | Package |
|---|---|
| ChatGPT | `packages/Neptune_prompt_openai.zip` |
| Claude | `packages/Neptune_prompt_anthropic.zip` |
| Gemini | `packages/Neptune_prompt_google_gemini.zip` |
| DeepSeek | `packages/Neptune_prompt_deepseek.zip` |
| Qwen | `packages/Neptune_prompt_alibaba_qwen.zip` |

Each zip holds a short `README.txt` and three self-contained instruction files (rules followed by the matching syntax manual):

| File | Task |
|---|---|
| `en2lfr.txt` | English description → LFR code |
| `en2mint.txt` | English description → MINT netlist |
| `lfr2en.txt` | LFR code → plain-English explanation |

## Use

1. Start a new chat.
2. Upload the zip, or upload or paste only the `.txt` for your task. Pasting the text works in every chat UI. Some UIs also take it as a system / custom instruction.
3. In the same message, describe the device in plain English and end with "Write LFR code for this device." or "Write MINT code for this device." For `lfr2en`, paste the LFR source.
4. The model replies with one ` ```lfr ` or ` ```mint ` block. Copy it into Neptune GUI → **Editor** (or a `.lfr` / `.mint` file) and **Compile**.

Example request:

```text
I want a device called "demo" with two fluid inputs a and b and one fluid output y.
a and b are combined in one serpentine mixer whose output leaves through y.
Write LFR code for this device.
```

If compile fails, paste the compiler error into the same chat and ask for a corrected block.

The packages contain no secrets, only instructions and reference text. Keep API keys out of git and screenshots.

## For maintainers

**Sources** (edit these, never the zips):

```text
Prompt/
├── README.md                  this file (the GUI /prompt/steps page renders it)
├── LFR_SYNTAX_MANUAL.txt      LFR quick reference, appended to en2lfr and lfr2en
├── MINT_SYNTAX_MANUAL.txt     MINT quick reference, appended to en2mint
├── <provider>/en2lfr_system.txt
├── <provider>/en2mint_system.txt
├── <provider>/lfr2en_system.txt
├── build_packages.py          builds packages/*.zip
└── packages/Neptune_prompt_<provider>.zip
```

After any edit run `python Prompt/build_packages.py` and commit the sources and zips together. The zips are deterministic: unchanged sources give byte-identical zips.

**Keep aligned.**
- Copy the whole `Neptune_2026/Prompt/` to `NeptuneGUI_2026/src/Prompt/` in the same pass. `Neptune_2026/Prompt/` is the source of truth.
- Prompt files live only in these two places, never in `Microfluidics-Benchmarks` (a case repository).

**Provider folders.** The five `*_system.txt` sets are identical except for a two- or three-line `## Provider note`. Make a rule change in one provider, copy it to the other four, and keep each provider note.

**Rules every `en2lfr_system.txt` must keep**, each placed next to the feature it constrains:
- one fenced LFR block and nothing else;
- port groups separated by commas in `module name( ... )`, never semicolons;
- ports are only `finput` / `foutput` / `control`;
- metering uses `%`, control routing uses `distribute@(ctrl)` (no ternary);
- an ordinary mix is binary `+`;
- `#MAP "<TECH>" "<op>"` is quoted, sits inside the module body above its assign, and is used for single-stream components (`~`) or `#MAP "MUX"|"YTREE" "assign"`;
- `#CONSTRAIN` sets geometry only;
- backtick-import is path-only (`` `import "library/X.lfr" ``) with named port maps, DIYcomponent sides take `None`, and the nozzle uses `#TERMINAL`;
- interface counts match the request, every output is driven, and the reply ends with a self-check.

**Rules every `en2mint_system.txt` must keep:**
- one fenced MINT block;
- `DEVICE` / `LAYER FLOW` / optional `LAYER CONTROL` / `END LAYER`;
- connections use `CHANNEL name from comp term to comp term ;`;
- terminal numbers follow `MINT_SYNTAX_MANUAL.txt`;
- library parts are one component with the given entity, parameters and terminals;
- a valve is a control PORT + `VALVE3D on <flow channel>` + a control CHANNEL;
- MUX control terminals start at 2+leafs.

**When compiler behavior changes**, update in the same pass:
- `docs/LFR_MINT_LANGUAGE_MANUAL.md`, `docs/LFR_READABLE_SYNTAX_SPEC_V2.md` and the wikis (`docs/LFR_TestCases_wiki/`, `docs/MINT_TestCases_wiki/`);
- the two manuals here;
- the `*_system.txt` files;
- the zips (rebuild).

The GUI References page (`NeptuneGUI_2026/src/views/dashboard/References.vue`) links to the same docs.

**Where language behavior lives** (for prompt questions that are really compiler questions):

| Behavior | Location |
|---|---|
| LFR grammar | `pylfr/lfrX.g4` |
| LFR imports | `pylfr/lfr/preprocessor.py` |
| LFR compile entry | `pylfr/lfr/api.py` |
| LFR to netlist | `pylfr/lfr/netlistgenerator/` |
| MINT | `pylfr/pymint/` (IMPORT / UF modules: `docs/LFR_MINT_LANGUAGE_MANUAL.md` §3.1.1) |
| MINT JSON model | `pyparchmint` |
