'''Permission gate for operations that can affect the outside world.'''
from dataclasses import dataclass

@dataclass(frozen=True)
class ActionDecision:
    allowed: bool
    reason: str

class PermissionPolicy:
    def __init__(self, system_actions_enabled: bool = False):
        self.system_actions_enabled = system_actions_enabled

    def evaluate(self, action: str, user_confirmed: bool = False) -> ActionDecision:
        if action in {"delete_file", "send_message", "purchase", "shell_command", "unlock_device"}:
            if not user_confirmed:
                return ActionDecision(False, "Confirmation explicite requise.")
        if action in {"shell_command", "unlock_device"} and not self.system_actions_enabled:
            return ActionDecision(False, "Cette catégorie d'action est désactivée dans la configuration.")
        return ActionDecision(True, "Autorisation accordée par la politique locale.")
