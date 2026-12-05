'''Core conversational logic for the first offline prototype.'''
from .memory import MemoryStore

class JarvisAssistant:
    def __init__(self, memory: MemoryStore):
        self.memory = memory

    def respond(self, message: str) -> str:
        text = message.strip()
        if not text:
            return "Je vous écoute."

        lowered = text.casefold()
        if lowered.startswith(("souviens-toi que ", "souviens toi que ", "mémorise que ")):
            fact = text.split(" que ", 1)[1].strip()
            if fact:
                self.memory.remember(fact)
                return "C'est enregistré dans ma mémoire locale."
            return "Quelle information dois-je retenir ?"

        if "que sais-tu" in lowered or "mes souvenirs" in lowered:
            entries = self.memory.recent(10)
            if not entries:
                return "Ma mémoire locale est encore vide."
            return "Voici les éléments récents de ma mémoire :\n" + "\n".join(
                f"- {content}" for _, content, _ in entries
            )

        if lowered in {"bonjour", "salut", "bonjour jarvis", "salut jarvis"}:
            return "Bonjour. J.A.R.V.I.S. est opérationnel. Que puis-je faire pour vous ?"

        return (
            "J'ai bien reçu votre demande. Mon moteur de dialogue est actuellement en mode "
            "prototype local : la compréhension avancée, la recherche web et les commandes "
            "vocales seront ajoutées dans les prochaines versions."
        )
