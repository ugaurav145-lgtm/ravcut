from app.ai.providers import from_env
from app.ai.schema import parse
from app.engine.director import Scene, build_system, clean, resolve
from app.engine.state import Memory, knowledge_block, relationship_block

scene = Scene("college canteen", "lunch break", ["Isha", "Meher", "Vivaan", "Kabir"])
memories = [Memory("The user returned Meher's notes yesterday", ["Meher"])]
relations = {"Isha": (0, 100), "Meher": (10, 20), "Kabir": (30, 0)}
turns = [
    "Kya hua bhai?",
    "To Meher: haan. To Isha: tum har baar shak kyu karti ho? To Kabir: bhai hai tu mera",
    "Maine sawaal Meher se kiya tha, tumse nahi.",
    "Vivaan, maine dekh liya tujhe badge palatte hue",
    "Isha, tumhe pata hai maine kal notes ka kya kiya?",
    "Waise aaj canteen me kya milta hai?",
]

with open("engine_benchmark.md", "w", encoding="utf-8") as out:
    for kind in ("PRIMARY", "FALLBACK"):
        provider = from_env(kind)
        history, last = [], None
        out.write(f"## {kind}\n")
        for text in turns:
            targets = resolve(text, scene.present, last)
            last = targets[-1] if targets else last
            system = (
                build_system(scene, targets)
                + knowledge_block(memories, scene.present)
                + relationship_block(relations, scene.present)
            )
            history.append({"role": "user", "content": text})
            out.write(f"\n**{text}**\nTargets: {targets}\n")
            try:
                reply = provider.complete(system, history[-7:])
                parsed = parse(reply.text, scene.present)
                segments = getattr(parsed, "segments", parsed)
                kept, problems = clean(segments, targets, scene.present)
                for s in kept:
                    out.write(f"- {s.speaker or 'Narration'}: {s.text}\n")
                out.write(f"Problems: {problems}\n")
                history.append({"role": "assistant", "content": reply.text})
            except Exception as error:
                out.write(f"ERROR: {type(error).__name__}: {error}\n")
                history.pop()
