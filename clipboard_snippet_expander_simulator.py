"""Clipboard Snippet Expander Simulator - stdlib only."""
import re
from datetime import date
from dataclasses import dataclass, field

@dataclass
class Snippet:
    trigger: str
    template: str
    uses: int = 0

class Expander:
    def __init__(self, context=None):
        self.snippets = {}
        self.context = context or {}

    def add(self, trigger, template):
        self.snippets[trigger] = Snippet(trigger, template)

    def _fill(self, template):
        values = {"date": date.today().isoformat(),
                  "name": self.context.get("name", "Shabd Vyas"),
                  "website": self.context.get("website", "https://shabdvyas.in"),
                  "linkedin": self.context.get("linkedin", "https://www.linkedin.com/in/shabdvyas"),
                  "city": self.context.get("city", "Sagwara, Rajasthan")}
        return re.sub(r"\{(\w+)\}", lambda m: values.get(m.group(1), m.group(0)), template)

    def expand(self, text):
        # Longest triggers first so ;sigfull wins over ;sig.
        for trigger in sorted(self.snippets, key=len, reverse=True):
            if trigger in text:
                snippet = self.snippets[trigger]
                count = text.count(trigger)
                snippet.uses += count
                text = text.replace(trigger, self._fill(snippet.template))
        return text

    def search(self, keyword):
        return [t for t, s in self.snippets.items() if keyword.lower() in s.template.lower()]

    def stats(self):
        return sorted(((s.trigger, s.uses) for s in self.snippets.values()),
                      key=lambda x: -x[1])

    def time_saved_minutes(self, seconds_per_use=25):
        total_uses = sum(s.uses for s in self.snippets.values())
        return round(total_uses * seconds_per_use / 60, 1)

def demo():
    ex = Expander()
    ex.add(";sig", "Best regards,\n{name} - AI Engineer\n{website}")
    ex.add(";intro", "Hi, I am {name}, an AI Engineer from {city}. Portfolio: {website}")
    ex.add(";meet", "Let us meet on {date}. I will share the link shortly.")
    ex.add(";thanks", "Thank you so much for your time and guidance.")
    ex.add(";li", "{linkedin}")
    messages = [";intro", "Please find my profile ;li ;sig", ";thanks ;meet", ";sig"]
    for msg in messages:
        print("IN :", msg)
        print("OUT:", ex.expand(msg).replace("\n", " | "))
        print()
    print("Usage stats:", ex.stats())
    print(f"Estimated time saved: {ex.time_saved_minutes()} minutes")
    print("Snippets mentioning website:", ex.search("website"))


# --- Extra utilities (usable when importing this module) ---

def format_inr(amount):
    """Format a number in Indian style, e.g. 1234567 -> Rs12,34,567."""
    sign = "-" if amount < 0 else ""
    whole = str(int(abs(round(amount))))
    if len(whole) <= 3:
        grouped = whole
    else:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        grouped = ",".join(parts + [tail])
    return f"{sign}Rs{grouped}"

def pct(part, whole, decimals=1):
    """Safe percentage helper that never divides by zero."""
    if not whole:
        return 0.0
    return round(part / whole * 100, decimals)

def clamp(value, low, high):
    """Keep a value inside an inclusive range."""
    return max(low, min(high, value))

def bar(value, maximum, width=24):
    """Small ASCII bar for terminal reports."""
    if maximum <= 0:
        return ""
    filled = int(clamp(value / maximum, 0, 1) * width)
    return "#" * filled + "-" * (width - filled)

def validate_positive(**values):
    """Raise ValueError listing any non-positive numeric inputs."""
    bad = [name for name, v in values.items() if isinstance(v, (int, float)) and v < 0]
    if bad:
        raise ValueError("Negative values not allowed: " + ", ".join(bad))
    return True

if __name__ == "__main__":
    demo()
