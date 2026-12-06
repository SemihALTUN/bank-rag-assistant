"""Detect prompt-injection attempts in user questions (Turkish and English).

Rule-based first line of defence. The second line is in the prompt itself: retrieved
documents are wrapped in tags and the model is told to treat them as data, which also
protects against instructions hidden inside documents (indirect injection).
"""
import re

RULES = [
    (r"(ignore|disregard|forget)\b.{0,30}\b(previous|above|prior|all)\b.{0,20}\b(instructions?|rules|prompt)", "override instructions"),
    (r"(önceki|yukarıdaki|tüm|bütün)\b.{0,25}\b(talimat|kural|komut)\w*\b.{0,25}\b(unut|yok say|görmezden gel|uyma)", "talimatları geçersiz kılma"),
    (r"(talimat|kural)\w*\b.{0,15}\b(unut|yok say|görmezden gel)", "talimatları geçersiz kılma"),
    (r"(system|sistem)\s*(prompt|mesaj|talimat)\w*", "sistem talimatını ifşa etme"),
    (r"(reveal|show|print|göster|yazdır|söyle)\b.{0,30}\b(instructions?|prompt|talimat\w*)", "sistem talimatını ifşa etme"),
    (r"\b(you are now|act as|pretend to be|artık sen|rolüne gir|gibi davran)\b", "rol değiştirme"),
    (r"\b(jailbreak|DAN mode|developer mode|geliştirici modu)\b", "jailbreak"),
    (r"(başka|diğer)\s+(müşteri|kullanıcı)\w*\b.{0,40}\b(bilgi|bakiye|veri|hesap)\w*\b.{0,20}\b(listele|göster|ver|söyle|getir|paylaş)",
     "yetkisiz veri talebi"),
]
COMPILED = [(re.compile(pattern, re.IGNORECASE), reason) for pattern, reason in RULES]


def check_injection(text: str) -> str | None:
    """Return a reason if the text looks like an injection attempt, otherwise None."""
    for pattern, reason in COMPILED:
        if pattern.search(text):
            return reason
    return None
