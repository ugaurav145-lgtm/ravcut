import json
import re
import time
from app.ai.providers import from_env
from app.engine.director import Scene, build_system, resolve
from app.engine.followup import followup_note
from app.engine.relations import react
from app.engine.resilient import Resilient
from app.engine.state import knowledge_block, relationship_block, relevant
from app.engine.story import EVENTS, NOTES_RETURNED, advance, overhear, story_facts
from app.engine.turn import run_turn

CAST = ["Isha", "Meher", "Vivaan", "Kabir"]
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


def new_scene():
    return Scene("college canteen", "lunch break", list(CAST))


def chat(out, provider):
    scene, memories = new_scene(), story_facts()
    relations = {"Isha": (0, 100), "Meher": (10, 20), "Kabir": (30, 0)}
    history, seen, previous, last = [], [], [], None
    calls, no_narration = 0, 0
    for number, text in enumerate(TURNS, 1):
        time.sleep(8)
        scene, event = advance(scene, number)
        extra = list(event.enter) if event else []
        targets = resolve(text, scene.present, last)
        last = targets[-1] if targets else last
        react(text, targets, relations, seen)
        system = (
            build_system(scene, targets)
            + knowledge_block(relevant(memories, text), targets or scene.present)
            + relationship_block(relations, scene.present)
        )
        if event:
            system += f"\nNew event now: {event.description}. Show it in the narration."
        past = [e for e in EVENTS if e.turn < number]
        gone = [n for e in past for n in e.leave]
        if gone:
            system += f"\nAlready left: {', '.join(gone)}."
        muted = [e.topic for e in past if e.topic and not re.search(e.topic, text, re.I)]
        settled = [n for n in scene.present if n not in extra]
        earlier = [m["content"] for m in history if m["role"] == "user"]
        system += followup_note(text, earlier, targets, scene.present)
        history.append({"role": "user", "content": text})
        out.write(f"\n**{text}**\nTargets: {targets}\n")
        try:
            kept, problems, raws = run_turn(
                provider, system, history[-7:], targets, scene.present,
                extra, previous, settled, muted
            )
        except Exception as error:
            out.write(f"ERROR: {type(error).__name__}: {error}\n")
            history.pop()
            continue
        previous += [s.text for s in kept]
        calls += len(raws)
        no_narration += not any(s.speaker is None for s in kept)
        for s in kept:
            out.write(f"- {s.speaker or 'Narration'}: {s.text}\n")
            if s.speaker:
                overhear(memories[0], s.text, scene.present, NOTES_RETURNED)
        out.write(f"Problems: {problems}\n")
        history.append({"role": "assistant", "content": json.dumps(
            {"segments": [{"speaker": s.speaker, "text": s.text} for s in kept]},
            ensure_ascii=False,
        )})
    out.write(f"\nSUMMARY: calls={calls} turns={len(TURNS)} without_narration={no_narration}\n")


def repeat(out, provider, title, system, messages, target, times):
    out.write(f"\n{title}\n")
    for i in range(times):
        time.sleep(8)
        try:
            kept, _, _ = run_turn(provider, system, messages, [target], list(CAST))
            out.write(
                f"{i + 1}. "
                + " | ".join(f"{s.speaker or 'Narration'}: {s.text}" for s in kept)
                + "\n"
            )
        except Exception as error:
            out.write(f"{i + 1}. ERROR: {type(error).__name__}: {error}\n")


def main():
    with open("engine_benchmark.md", "w", encoding="utf-8") as out:
        for kind in ("PRIMARY", "FALLBACK"):
            backup = from_env("FALLBACK") if kind == "PRIMARY" else None
            provider = Resilient(from_env(kind), backup)
            out.write(f"## {kind}\n")
            chat(out, provider)
            question = "Vivaan, maine dekh liya tujhe badge palatte hue"
            system = (
                build_system(new_scene(), ["Vivaan"])
                + knowledge_block(story_facts()[1:], CAST)
            )
            repeat(out, provider, "BADGE CHECK", system,
                   [{"role": "user", "content": question}], "Vivaan", 5)
            first = "Meher, tumhara favourite subject kya hai?"
            again = "Maine sawaal Meher se kiya tha, tumse nahi."
            messages = [
                {"role": "user", "content": first},
                {"role": "assistant", "content": json.dumps({"segments": [
                    {"speaker": "Isha", "text": "Subject chhodo, pehle apna lunch khatam karo."}
                ]})},
                {"role": "user", "content": again},
            ]
            system = (
                build_system(new_scene(), ["Meher"])
                + followup_note(again, [first], ["Meher"], CAST)
            )
            repeat(out, provider, "FOLLOWUP CHECK", system, messages, "Meher", 3)
            out.write(f"Backup used: {provider.used.count('backup')} times\n")


if __name__ == "__main__":
    main()
