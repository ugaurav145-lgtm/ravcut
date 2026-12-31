import time
from app.ai.providers import ProviderError, from_env
from app.ai.router import cost
from app.ai.schema import parse

CAST = {"Isha", "Meher", "Vivaan", "Kabir", "Miss Sharma"}
SYSTEM = """You write a college drama set at a fictional college. All characters are adults. Present: Isha (sharp, proud, not easily impressed), Meher (calm, fair), Vivaan (sly, acts innocent), Kabir (joker), Miss Sharma (strict teacher). Language rules: - Narration AND dialogue must be in Hinglish: Hindi written in Roman letters, with common English words. - Never write narration in English sentences. - Good narration: "Isha apni file band karke nazar uthati hai." - Bad narration: "Isha closes her file and looks up." Story rules: - React to the user's message. Never repeat, quote or rephrase it back. - The addressed character answers first. Not everyone speaks. - Keep it short: at most 5 segments. - Never write the user's words, actions, thoughts or feelings. Return only JSON: {"segments":[{"speaker":null,"text":"narration"},{"speaker":"Isha","text":"dialogue"}]}"""
CASES = [
    "Kya hua bhai?",
    "To Meher: haan. To Isha: tum har baar shak kyu karti ho? To Kabir: bhai hai tu mera",
    "Maine sawaal Meher se kiya tha, tumse nahi.",
    "Vivaan, maine dekh liya tujhe badge palatte hue 😅",
    "Sorry Isha, pichli baat zyada ho gayi thi.",
    "Waise aaj canteen me kya milta hai?",
]

providers = [p for p in (from_env("PRIMARY"), from_env("FALLBACK")) if p]
if not providers:
    raise SystemExit("No API key or model set")

lines = ["# Benchmark"]
for p in providers:
    lines.append(f"\n## {p.model}")
    for case in CASES:
        start = time.time()
        try:
            reply = p.complete(SYSTEM, [{"role": "user", "content": case}])
        except ProviderError as e:
            lines.append(f"\n**{case}**\nERROR: {e}")
            continue
        try:
            parse(reply.text, CAST)
            valid = "OK"
        except ValueError:
            valid = "BAD FORMAT"
        lines.append(
            f"\n**{case}**\n\n{reply.text}\n\n"
            f"Format: {valid} | {time.time() - start:.1f}s | "
            f"tokens {reply.input_tokens}/{reply.output_tokens} | cost USD {cost(p, reply)}"
        )

with open("benchmark.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
