"""D27: the site gathers what its sources say and adds no reading, inference or computation of its own.

Words such as "computed" stay allowed where they describe a source's own work ("precomputed constants",
"computed results"); the test looks for the site speaking about its own reading or inference.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

OWN_READING = re.compile(
    r"\b(?:our|my) (?:own )?(?:reading|inference|interpretation|estimate|computation)\b"
    r"|\binference\b|\bwe (?:computed|infer|estimate)\b|\bwe calculated\b",
    re.IGNORECASE,
)


def _strings(value: object, where: str):
    if isinstance(value, str):
        yield where, value
    elif isinstance(value, dict):
        for key, item in value.items():
            if key != "selection":  # provenance of the exchange list, never rendered
                yield from _strings(item, f"{where}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from _strings(item, f"{where}[{index}]")


class OwnReadingTest(unittest.TestCase):
    def test_no_data_or_lesson_text_states_our_own_reading(self):
        found = []
        for path in sorted((ROOT / "data").rglob("*.json")):
            for where, text in _strings(json.loads(path.read_text(encoding="utf-8")), path.relative_to(ROOT).as_posix()):
                if OWN_READING.search(text):
                    found.append(f"{where}: {OWN_READING.search(text).group(0)!r}")
        for path in sorted((ROOT / "content").rglob("*.html")):
            match = OWN_READING.search(path.read_text(encoding="utf-8"))
            if match:
                found.append(f"{path.relative_to(ROOT).as_posix()}: {match.group(0)!r}")
        self.assertEqual(found, [])

    def test_the_quantum_data_has_no_forecast_field(self):
        quantum = json.loads((ROOT / "data" / "quantum.json").read_text(encoding="utf-8"))
        keys = set()

        def walk(value):
            if isinstance(value, dict):
                keys.update(value)
                for item in value.values():
                    walk(item)
            elif isinstance(value, list):
                for item in value:
                    walk(item)

        walk(quantum)
        self.assertFalse({key for key in keys if "forecast" in key.casefold() or "prediction" in key.casefold()})


if __name__ == "__main__":
    unittest.main()
