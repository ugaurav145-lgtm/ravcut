from app.engine.continuity import polish
from app.engine.director import clean
from app.engine.parse import parse_reply


def run_turn(provider, system, history, targets, present, extra=(), previous=(), settled=(), muted=()):
    """One model call; a second only if the first reply is unusable."""
    raws, best, prompt = [], ([], ["empty reply"]), system
    for _ in range(2):
        raw = provider.complete(prompt, history).text
        raws.append(raw)
        try:
            segments = parse_reply(raw, present)
        except ValueError:
            segments = []
        kept, _problems = clean(segments, targets, present, extra)
        kept = polish(kept, targets, list(previous), settled, muted)
        spoke = {s.speaker for s in kept}
        problems = [f"no reply from {t}" for t in targets if t not in spoke]
        if kept and not problems:
            return kept, [], raws
        if any(s.speaker for s in kept):
            best = (kept, problems)
        prompt = (
            system
            + "\nYour last answer was unusable. Return valid JSON with "
            "a segments list. These characters must speak: "
            + (", ".join(targets) or "one present character")
            + "."
        )
    return best[0], best[1], raws
