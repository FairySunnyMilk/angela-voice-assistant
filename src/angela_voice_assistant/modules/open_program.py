import os
import subprocess

import transliterate as tr
from Levenshtein import distance

from angela_voice_assistant.config import config


class open:
    """Находит исполняемый файл и запускает приложение."""

    def __init__(self) -> None:
        self.pr_pa = config.PROGRAMM_PATH
        self.programs: list[str] = self.sort_pr()
        self.applications: dict[str, str] = {}

        for name in self.programs:
            full_path = os.path.join(self.pr_pa, name)
            aliases = {
                name.casefold().strip(),
                self.trans(name).casefold().strip(),
            }

            for alias in aliases:
                if alias:
                    self.applications[alias] = full_path

        for name, path in config.ADD_PROGRAMM.items():
            normalized_name = name.casefold().strip()
            if normalized_name:
                self.applications[normalized_name] = path

    def trans(self, text: str) -> str:
        try:
            return tr.translit(text, "ru")
        except Exception:
            return text

    def get_executables(self) -> list[str]:
        result: list[str] = []

        for name in os.listdir(self.pr_pa):
            path = os.path.join(self.pr_pa, name)
            if os.path.isfile(path) and os.access(path, os.X_OK):
                result.append(name)

        return result

    def sort_pr(self, separators: str = "-_. /") -> list[str]:
        kept: list[str] = []

        for name in sorted(set(self.get_executables()), key=lambda item: (len(item), item)):
            if not any(
                name == short
                or (
                    name.startswith(short)
                    and len(short) < len(name)
                    and name[len(short)] in separators
                )
                for short in kept
            ):
                kept.append(name)

        return sorted(kept)

    def comparison(self, in_text: str) -> str:
        in_text = " ".join(in_text.casefold().strip().split())

        if not in_text:
            return ""

        exact_match = self.applications.get(in_text)
        if exact_match:
            return exact_match

        best_name = ""
        best_distance = len(in_text) + len(max(self.applications, key=len))
        best_path = ""

        for name, path in self.applications.items():
            current_distance = distance(in_text, name)
            if current_distance < best_distance:
                best_name = name
                best_distance = current_distance
                best_path = path

        allowed_distance = max(1, len(in_text) // 5)

        if best_name and best_distance <= allowed_distance:
            return best_path

        return ""

    def start_program(self, text: str) -> bool:
        result = self.comparison(text)

        if not result:
            return False

        if not os.path.isfile(result) or not os.access(result, os.X_OK):
            return False

        try:
            subprocess.Popen([result])
            return True
        except OSError as error:
            print("Ошибка запуска приложения:", error)
            return False
