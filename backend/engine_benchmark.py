import json
import time

from app.ai.providers import from_env
from app.ai.schema import parse
from app.engine.continuity import polish
from app.engine.director import Scene, build_system, clean, resolve
from app.engine.relations import react
from app.engine.state import Memory, knowledge_block, relationship_block
from app.engine.story import NOTES_RETURNED, advance, overhear
from app.engine.turn import run_turn

turns = [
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
        scene = Scene("college canteen", "lunch break", ["Isha", "Meher", "Vivaan", "Kabir"])
        memories = [Memory("The user returned Meher's notes yesterday", ["Meher"])]
        relations = {"Isha": (0, 100), "Meher": (10, 20), "Kabir": (30, 0)}
        provider = from_env(kind)
        history, last = [], None
        seen, previous = [], []
        out.write(f"## {kind}\n")
        for number, text in enumerate(turns, 1):
            time.sleep(8)
            before = scene.present
            scene, event = advance(scene, number)
            extra = list(event.enter) if event else []
            if event:
                witnesses = list(dict.fromkeys(before + scene.present))
                memories.append(Memory(event.description, witnesses))
            targets = resolve(text, scene.present, last)
            last = targets[-1] if targets else last
            react(text, targets, relations, seen)
            system = (
                build_system(scene, targets)
                + knowledge_block(memories, scene.present)
                + relationship_block(relations, scene.present)
            )
            history.append({"role": "user", "content": text})
            try:
                kept, problems, raws = run_turn(
                    provider, system, history[-7:], targets, scene.present, extra, previous
                )
                previous += [s.text for s in kept]
                for s in kept:
                    if s.speaker:
                        overhear(memories[0], s.text, scene.present, NOTES_RETURNED)
            except Exception as error:
                out.write(f"ERROR: {type(error).__name__}: {error}\n")
                if history:
                 history.pop()
                continue
            if number == 1:
                memories.append(NOTES_RETURNED)
            out.write(f"\n### Turn {number}: {text}\n")
            out.write(f"targets={targets} present={scene.present} problems={problems}\n")
            for attempt, raw in enumerate(raws, 1):
                out.write(f"attempt {attempt}: `{raw}`\n")
            for segment in kept:
                out.write(f"- **{segment.speaker or 'Narrator'}**: {segment.text}\n")
            if kept:
                try:
                    raw_text = raws[-1]
                    parse(raw_text)
                except ValueError:
                    raw_text = json.dumps({"segments": [s.model_dump() for s in kept]}, ensure_ascii=False)
            history.append({"role": "user", "content": text})
            history.append({"role": "assistant", "content": raw_text})
            if len(history) > 12:
                history.pop(0)
                history.pop(0)
