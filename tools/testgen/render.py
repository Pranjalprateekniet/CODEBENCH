"""Bundle -> JSON text: indented, with one test case per line, so git diffs of
generated suites stay readable. Kept apart from build.py, which holds the gates."""

import json


def render(bundle):
    """Indented JSON with one test case per line, like the hand-written suites."""
    data = bundle.model_dump(mode="json")
    inline = []

    def hold(value):
        inline.append(json.dumps(value, separators=(", ", ": ")))
        return f"@@INLINE{len(inline) - 1}@@"

    data["signature"]["params"] = [hold(p) for p in data["signature"]["params"]]
    for key in ("public_cases", "private_cases"):
        data[key] = [hold(c) for c in data[key]]
    brute = data["brute_force"]
    brute["generated_inputs"] = [hold(i) for i in brute["generated_inputs"]]
    text = json.dumps(data, indent=2)
    # The quoted placeholder cannot occur inside a JSON string: inner quotes are escaped.
    for i, raw in enumerate(inline):
        text = text.replace(f'"@@INLINE{i}@@"', raw, 1)
    return text + "\n"
