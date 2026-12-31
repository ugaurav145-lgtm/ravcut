from app.ai.providers import from_env
from app.ai.schema import parse
from app.engine.director import Scene, build_system, clean, resolve
from app.engine.state import Memory, knowledge_block, relationship_block
from app.engine.story import NOTES_RETURNED, advance, overhear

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
        scene = Scene("college canteen", "lunch break", ["Isha", "Meher", "Vivaan", "Kabir"])
        memories = [Memory("The user returned Meher's notes yesterday", ["Meher"])]
        provider = from_env(kind)
        history, last = [], None
        out.write(f"## {kind}\n")
        for number, text in enumerate(turns, 1):
            before = scene.present
            scene, event = advance(scene, number)
            extra = list(event.enter) if event else []
            if event:
                witnesses = list(dict.fromkeys(before + scene.present))
                memories.append(Memory(event.description, witnesses))
            targets = resolve(text, scene.present, last)
            last = targets[-1] if targets else last
            system = (
                build_system(scene, targets)
                + knowledge_block(memories, scene.present)
                + relationship_block(relations, scene.present)
            )
            if event:
                system += f"\nNew event now: {event.description}. Show it in the narration."
            history.append({"role": "user", "content": text})
            out.write(f"\n**{text}**\nTargets: {targets}\n")
            try:
                reply = provider.complete(system, history[-7:])
                parsed = parse(reply.text, scene.present)
                segments = getattr(parsed, "segments", parsed)
                kept, problems = clean(segments, targets, scene.present, extra)
                for s in kept:
                    if s.speaker:
                        overhear(memories[0], s.text, scene.present, NOTES_RETURNED)
                for s in kept:
                    out.write(f"- {s.speaker or 'Narration'}: {s.text}\n")
                out.write(f"Problems: {problems}\n")
                out.write(f"Present: {scene.present}\nNotes known by: {memories[0].witnesses}\n")
                history.append({"role": "assistant", "content": reply.text})
            except Exception as error:
                out.write(f"ERROR: {type(error).__name__}: {error}\n")
                history.pop()
