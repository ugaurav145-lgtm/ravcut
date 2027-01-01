import json
import re
import time

from app.ai.providers import from_env
from app.engine.director import Scene, build_system, resolve
from app.engine.relations import react
from app.engine.resilient import Resilient
from app.engine.state import Memory, knowledge_block, relationship_block, relevant
from app.engine.story import EVENTS, NOTES_RETURNED, advance, overhear, story_facts
from app.engine.turn import run_turn

TURNS = [
    "Kya hua bhai?",
    "To Meher: haan. To Isha: tum har baar shak kyu karti ho? To Kabir: bhai hai tu mera",
    "Maine sawaal Meher se kiya tha, tumse nahi.",
    "Vivaan, maine dekh liya tujhe badge palatte hue",
    "Isha, tumhe pata hai maine kal notes ka kya kiya?",
    "Waise aaj canteen me kya milta hai?",
    "Sorry Isha, pichli baat zyada ho gayi thi.",
    "Sorry Isha.",
]

with open("engine_benchmark.md", "w", encoding="utf-8") as out:
    for kind in ("PRIMARY", "FALLBACK"):
        backup = from_env("FALLBACK") if kind == "PRIMARY" else None
        provider = Resilient(from_env(kind), backup)
        scene = Scene("college canteen", "lunch break", ["Isha", "Meher", "Vivaan", "Kabir"])
        memories = story_facts()
        calls, no_narration = 0, 0
        relations = {"Isha": (0, 100), "Meher": (10, 20), "Kabir": (30, 0)}
        history, seen, previous, last = [], [], [], None
        out.write(f"## {kind}\n")

        for number, text in enumerate(TURNS, 1):
            time.sleep(8)
            scene, event = advance(scene, number)
            extra = list(event.enter) if event else []

            targets = resolve(text, scene.present, last)
            last = targets[-1] if targets else last
            react(text, targets, relations, seen)
            system = (build_system(scene, targets)
                      + knowledge_block(relevant(memories, text), scene.present)
                      + relationship_block(relations, scene.present))
            if event:
                system += f"\nNew event now: {event.description}. Show it in the narration."
            past = [e for e in EVENTS if e.turn < number]
            gone = [n for e in past for n in e.leave]
            if gone:
                system += f"\nAlready left: {', '.join(gone)}."
            muted = [e.topic for e in past if e.topic and not re.search(e.topic, text, re.I)]
            settled = [n for n in scene.present if n not in extra]

            history.append({"role": "user", "content": text})
            out.write(f"\n**{text}**\nTargets: {targets}\n")

            try:
                kept, problems, raws = run_turn(provider, system, history[-7:], targets,
                                                scene.present, extra, previous, settled, muted)
            except Exception as error:
                out.write(f"ERROR: {type(error).__name__}: {error}\n")
                history.pop()
                continue

            previous += [s.text for s in kept]
            calls += len(raws)
            no_narration += not any(s.speaker is None for s in kept)
            for raw in raws:
                out.write(f"RAW: {raw}\n")
            for s in kept:
                out.write(f"- {s.speaker or 'Narration'}: {s.text}\n")
                if s.speaker:
                    overhear(memories[0], s.text, scene.present, NOTES_RETURNED)
            out.write(f"Problems: {problems}\n")
            out.write(f"Present: {scene.present}\n")
            out.write(f"Notes known by: {memories[0].witnesses}\n")
            out.write(f"Relations: {relations}\n")
            history.append({"role": "assistant", "content": json.dumps(
                {"segments": [{"speaker": s.speaker, "text": s.text} for s in kept]},
                ensure_ascii=False)})
        out.write(f"\nSUMMARY: calls={calls} turns={len(TURNS)} without_narration={no_narration}\n")
        out.write("\nBADGE CHECK\n")
        facts = story_facts()[1:]
        scene = Scene(
            "college canteen",
            "lunch break",
            ["Isha", "Meher", "Vivaan", "Kabir"],
        )
        question = "Vivaan, maine dekh liya tujhe badge palatte hue"
        system = build_system(scene, ["Vivaan"]) + knowledge_block(
            facts, scene.present
        )
        for i in range(5):
            time.sleep(8)
            try:
                kept, _, _ = run_turn(
                    provider,
                    system,
                    [{"role": "user", "content": question}],
                    ["Vivaan"],
                    scene.present,
                )
                out.write(f"{i + 1}. " + " | ".join(s.text for s in kept) + "\n")
            except Exception as error:
                out.write(f"{i + 1}. ERROR: {error}\n")
        out.write(f"Backup used: {provider.used.count('backup')} times\n")
