from ..db import query


def record(user_id, attempts):
    for a in attempts:
        query(
            """INSERT INTO usage_log (user_id, model, input_tokens, output_tokens, cost_usd, ok)
            VALUES (:u, :m, :i, :o, :c, :ok)""",
            u=user_id,
            m=a.model,
            i=a.input_tokens,
            o=a.output_tokens,
            c=a.cost_usd,
            ok=a.ok,
        )
