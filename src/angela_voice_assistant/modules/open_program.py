import os
import re
import shlex
import shutil
import subprocess
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import TypedDict

import transliterate as tr
from Levenshtein import distance

from angela_voice_assistant.config import config


_FIELD_CODE: re.Pattern[str] = re.compile(r"%[fFuUick%]")
_NON_WORD: re.Pattern[str] = re.compile(r"[^0-9a-zа-яё]+", re.IGNORECASE)
_CYRILLIC: re.Pattern[str] = re.compile(r"[а-яё]", re.IGNORECASE)
_LATIN: re.Pattern[str] = re.compile(r"[a-z]", re.IGNORECASE)

_LATIN_DIGRAPHS: dict[str, str] = {
    "sch": "ш",
    "tch": "ч",
    "ph": "ф",
    "sh": "ш",
    "ch": "ч",
    "th": "т",
    "zh": "ж",
    "kh": "х",
    "ts": "ц",
    "ck": "к",
    "ng": "нг",
    "qu": "кв",
    "oo": "у",
    "ee": "и",
    "ea": "е",
    "ai": "ай",
    "ay": "ай",
    "ei": "ей",
    "ey": "ей",
    "ou": "оу",
    "au": "ау",
    "ie": "и",
    "ew": "ю",
    "ow": "оу",
    "oy": "ой",
    "oi": "ой",
}
_LATIN_TO_CYRILLIC: dict[str, str] = {
    "a": "а",
    "b": "б",
    "c": "к",
    "d": "д",
    "e": "е",
    "f": "ф",
    "g": "г",
    "h": "х",
    "i": "и",
    "j": "дж",
    "k": "к",
    "l": "л",
    "m": "м",
    "n": "н",
    "o": "о",
    "p": "п",
    "q": "к",
    "r": "р",
    "s": "с",
    "t": "т",
    "u": "у",
    "v": "в",
    "w": "в",
    "x": "кс",
    "y": "й",
    "z": "з",
}
_CYRILLIC_DIGRAPHS: dict[str, str] = {
    "кс": "x",
    "дж": "j",
    "ай": "i",
    "ей": "ei",
    "ой": "oy",
    "ий": "i",
    "ый": "y",
    "ия": "ia",
    "щ": "shch",
    "ш": "sh",
    "ч": "ch",
    "ж": "zh",
    "х": "kh",
    "ц": "ts",
}
_CYRILLIC_TO_LATIN: dict[str, str] = {
    "а": "a",
    "б": "b",
    "в": "v",
    "г": "g",
    "д": "d",
    "е": "e",
    "ё": "yo",
    "з": "z",
    "и": "i",
    "й": "y",
    "к": "k",
    "л": "l",
    "м": "m",
    "н": "n",
    "о": "o",
    "п": "p",
    "р": "r",
    "с": "s",
    "т": "t",
    "у": "u",
    "ф": "f",
    "ы": "y",
    "э": "e",
    "ю": "yu",
    "я": "ya",
    "ъ": "",
    "ь": "",
}

_DEFAULT_BIN_PATHS: tuple[str, ...] = (
    "/usr/bin",
    "/bin",
    "/usr/local/bin",
    "~/.local/bin",
)


class _DesktopEntry(TypedDict):
    name_values: dict[str, str]
    generic_name_values: dict[str, str]
    exec_line: str
    name_text: str
    generic_name_text: str


class open:
    """Ищет приложение по русскому названию и запускает его.

    Алгоритм: русское название -> транслит в латиницу -> нормализация ->
    /usr/share/applications -> каталог в /usr/share -> bin -> ничего.
    Сравнение гибкое: расстояние Левенштейна плюс скелет согласных.
    Ручные пути из ADD_PROGRAMM проверяются раньше всех.
    """

    def __init__(
        self,
        applications_paths: tuple[str, ...] | None = None,
        *,
        share_path: str | Path = "/usr/share",
        bin_paths: tuple[str, ...] | None = None,
    ) -> None:
        raw_applications_paths: tuple[str, ...] = applications_paths or config.APPLICATIONS_PATHS
        self.applications_paths: tuple[Path, ...] = tuple(
            Path(path).expanduser().resolve() for path in raw_applications_paths
        )
        self.share_path: Path = Path(share_path).expanduser().resolve()
        self.bin_paths: tuple[Path, ...] = tuple(
            Path(path).expanduser().resolve() for path in self._resolve_bin_paths(bin_paths)
        )

        self.programs: list[str] = []
        self.applications: dict[str, str] = {}
        self._application_index: list[tuple[str, str, str]] = []
        self._extra_index: list[tuple[str, str, str]] = []
        self._share_dirs: list[tuple[str, str, Path]] = self._collect_share_dirs()
        self._bin_entries: list[tuple[str, str, str]] = self._collect_bin_entries()

        desktop_entries: Iterator[tuple[Path, _DesktopEntry]] = self._desktop_entries()
        for desktop_file, entry in desktop_entries:
            exec_line: str = entry["exec_line"]
            if not exec_line:
                continue

            command: list[str] = self.parse_exec(exec_line, entry["name_text"])
            if not command or not self._is_runnable(command[0]):
                continue

            self.programs.append(entry["name_text"] or desktop_file.stem)
            command_value: str = shlex.join(command)

            aliases: set[str] = {
                desktop_file.stem,
                desktop_file.stem.split(".")[-1],
                Path(command[0]).name,
                Path(command[0]).stem,
            }
            name_values: dict[str, str] = entry["name_values"]
            generic_name_values: dict[str, str] = entry["generic_name_values"]
            for value in name_values.values():
                aliases.add(value)
            for value in generic_name_values.values():
                aliases.add(value)

            for alias in aliases:
                self._add_alias(command_value, alias, self.applications, self._application_index)

        extra_applications: dict[str, str] = config.ADD_PROGRAMM
        for name, path in extra_applications.items():
            candidate: Path = Path(path).expanduser()
            if candidate.is_file() and os.access(candidate, os.X_OK):
                self._add_alias(path, name, self.applications, self._extra_index)
            else:
                print(f"Путь из ADD_PROGRAMM недоступен, пропускаю: {name} -> {path}")

    def trans(self, text: str) -> str:
        try:
            return tr.translit(text, "ru")
        except Exception:
            return text

    @staticmethod
    def _normalize(text: str) -> str:
        lowered: str = text.casefold().replace("ё", "е")
        spaced: str = _NON_WORD.sub(" ", lowered)
        return " ".join(spaced.split())

    @staticmethod
    def _compact(text: str) -> str:
        return "".join(text.split())

    @staticmethod
    def _latin_to_cyrillic(text: str) -> str:
        result_chars: list[str] = []
        index: int = 0
        lowered: str = text.casefold()

        while index < len(lowered):
            matched: bool = False
            for size in (3, 2):
                chunk: str = lowered[index:index + size]
                replacement: str | None = _LATIN_DIGRAPHS.get(chunk)
                if replacement is not None:
                    result_chars.append(replacement)
                    index += size
                    matched = True
                    break

            if matched:
                continue

            char: str = lowered[index]
            result_chars.append(_LATIN_TO_CYRILLIC.get(char, char))
            index += 1

        return "".join(result_chars)

    @staticmethod
    def _cyrillic_to_latin(text: str) -> str:
        result_chars: list[str] = []
        index: int = 0
        lowered: str = text.casefold().replace("ё", "е")

        while index < len(lowered):
            chunk: str = lowered[index:index + 2]
            replacement: str | None = _CYRILLIC_DIGRAPHS.get(chunk)
            if replacement is not None:
                result_chars.append(replacement)
                index += 2
                continue

            char: str = lowered[index]
            result_chars.append(_CYRILLIC_TO_LATIN.get(char, char))
            index += 1

        return "".join(result_chars)

    @classmethod
    def normalize_for_search(cls, text: str) -> str:
        """Шаг 2-3 алгоритма: русский текст -> латиница -> читаемая нормализация."""
        normalized_russian: str = cls._normalize(text)
        latin_text: str = cls._cyrillic_to_latin(normalized_russian)
        return cls._normalize(latin_text)

    @staticmethod
    def _fix_latin_residue(text: str) -> str:
        fixed_chars: list[str] = []
        for char in text.casefold():
            if "a" <= char <= "z":
                fixed_chars.append(_LATIN_TO_CYRILLIC.get(char, char))
            else:
                fixed_chars.append(char)
        return "".join(fixed_chars)

    @classmethod
    def _skeleton(cls, text: str) -> str:
        normalized: str = cls._normalize(text)
        latin: str = cls._cyrillic_to_latin(normalized) if _CYRILLIC.search(normalized) else normalized
        compact_latin: str = cls._compact(latin)

        substitutions: tuple[tuple[str, str], ...] = (
            ("ph", "f"),
            ("shch", "s"),
            ("sh", "s"),
            ("ch", "c"),
            ("zh", "z"),
            ("kh", "h"),
            ("ck", "k"),
            ("qu", "k"),
            ("c", "k"),
            ("q", "k"),
            ("j", "g"),
            ("y", "i"),
            ("w", "v"),
        )
        for source, replacement in substitutions:
            compact_latin = compact_latin.replace(source, replacement)

        consonants: list[str] = []
        previous: str = ""
        for char in compact_latin:
            if char in "aeiou":
                continue
            if char == previous:
                continue
            consonants.append(char)
            previous = char

        return "".join(consonants)

    def _add_alias(
        self,
        command_value: str,
        alias: str,
        target: dict[str, str],
        index: list[tuple[str, str, str]],
    ) -> None:
        normalized: str = self._normalize(alias)
        if not normalized:
            return

        variants: set[str] = {normalized, self._compact(normalized)}

        library_form: str = self._normalize(self._fix_latin_residue(self.trans(normalized)))
        if library_form:
            variants.add(library_form)
            variants.add(self._compact(library_form))

        if _LATIN.search(normalized):
            phonetic_form: str = self._normalize(self._latin_to_cyrillic(normalized))
            variants.add(phonetic_form)
            variants.add(self._compact(phonetic_form))

        if _CYRILLIC.search(normalized):
            latin_form: str = self._normalize(self._cyrillic_to_latin(normalized))
            variants.add(latin_form)
            variants.add(self._compact(latin_form))

        for variant in variants:
            if not variant:
                continue
            target[variant] = command_value
            index.append((self._compact(variant), self._skeleton(variant), command_value))

    @staticmethod
    def _resolve_bin_paths(bin_paths: tuple[str, ...] | None) -> tuple[str, ...]:
        if bin_paths is not None:
            return bin_paths

        path_env: str = os.environ.get("PATH", "")
        from_path: list[str] = [part for part in path_env.split(os.pathsep) if part]
        seen: set[str] = set()
        resolved: list[str] = []
        for candidate in [*from_path, *_DEFAULT_BIN_PATHS]:
            key: str = os.path.abspath(os.path.expanduser(candidate))
            if key not in seen:
                seen.add(key)
                resolved.append(candidate)
        return tuple(resolved)

    def _collect_share_dirs(self) -> list[tuple[str, str, Path]]:
        collected: list[tuple[str, str, Path]] = []
        if not self.share_path.is_dir():
            return collected

        children: list[Path] = sorted(self.share_path.iterdir(), key=lambda item: item.name.casefold())
        for child in children:
            if not child.is_dir() or child.name.casefold() == "applications":
                continue
            key: str = self._compact(self.normalize_for_search(child.name))
            if key:
                collected.append((key, self._skeleton(child.name), child))
        return collected

    def _collect_bin_entries(self) -> list[tuple[str, str, str]]:
        collected: list[tuple[str, str, str]] = []
        seen_paths: set[str] = set()

        for directory in self.bin_paths:
            if not directory.is_dir():
                continue
            entries: list[Path] = sorted(directory.iterdir(), key=lambda item: item.name.casefold())
            for entry in entries:
                if not entry.is_file() or not os.access(entry, os.X_OK):
                    continue
                resolved_path: str = str(entry)
                if resolved_path in seen_paths:
                    continue
                seen_paths.add(resolved_path)
                key: str = self._compact(self.normalize_for_search(entry.name))
                if key:
                    collected.append((key, self._skeleton(entry.name), resolved_path))
        return collected

    @staticmethod
    def _best_match(
        query_compact: str,
        query_skeleton: str,
        candidates: Iterable[tuple[str, str, str]],
    ) -> tuple[str, float]:
        best_value: str = ""
        best_score: float = 2.0

        for compact_key, skeleton_key, command_value in candidates:
            score: float = 2.0

            if compact_key:
                compact_ratio: float = distance(query_compact, compact_key) / max(
                    len(query_compact), len(compact_key)
                )
                score = min(score, compact_ratio)

            if query_skeleton and skeleton_key:
                skeleton_ratio: float = distance(query_skeleton, skeleton_key) / max(
                    len(query_skeleton), len(skeleton_key)
                )
                score = min(score, skeleton_ratio)

            if score < best_score:
                best_score = score
                best_value = command_value
                if best_score == 0.0:
                    break

        return best_value, best_score

    def _executable_in_share_dir(
        self,
        directory: Path,
        query_compact: str,
        query_skeleton: str,
    ) -> str:
        candidates: list[tuple[str, str, str]] = []

        for base in (directory, directory / "bin"):
            if not base.is_dir():
                continue
            entries: list[Path] = sorted(base.iterdir(), key=lambda item: item.name.casefold())
            for entry in entries:
                if not entry.is_file() or not os.access(entry, os.X_OK):
                    continue
                candidates.append(
                    (
                        self._compact(self.normalize_for_search(entry.name)),
                        self._skeleton(entry.name),
                        str(entry),
                    )
                )
                candidates.append(
                    (
                        self._compact(self.normalize_for_search(entry.stem)),
                        self._skeleton(entry.stem),
                        str(entry),
                    )
                )

        best_value, best_score = self._best_match(query_compact, query_skeleton, candidates)
        return best_value if best_value and best_score <= 0.34 else ""

    @staticmethod
    def _parse_desktop_file(path: Path) -> dict[str, dict[str, str]] | None:
        entry: dict[str, dict[str, str]] = {}
        in_desktop_entry: bool = False

        try:
            lines: list[str] = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            return None

        for raw_line in lines:
            line: str = raw_line.strip()
            if not line or line.startswith(("#", ";")):
                continue
            if line.startswith("[") and line.endswith("]"):
                section: str = line[1:-1].strip()
                if in_desktop_entry:
                    break
                in_desktop_entry = section == "Desktop Entry"
                continue
            if not in_desktop_entry or "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()
            if not key:
                continue

            if "[" in key and key.endswith("]"):
                base_key, locale = key[:-1].split("[", 1)
                entry.setdefault(base_key, {})[locale] = value
            else:
                entry.setdefault(key, {})[""] = value

        return entry or None

    def _desktop_entries(self) -> Iterator[tuple[Path, _DesktopEntry]]:
        for directory in self.applications_paths:
            if not directory.is_dir():
                continue

            desktop_files: list[Path] = sorted(directory.glob("*.desktop"))
            for desktop_file in desktop_files:
                raw_entry: dict[str, dict[str, str]] | None = self._parse_desktop_file(desktop_file)
                if not raw_entry:
                    continue

                def values(key: str) -> dict[str, str]:
                    return raw_entry.get(key, {})

                def first_value(key: str) -> str:
                    localized: dict[str, str] = values(key)
                    return localized.get("ru") or localized.get("") or next(iter(localized.values()), "")

                hidden: str = first_value("Hidden").casefold()
                if hidden == "true" or "urlhandler" in desktop_file.stem.casefold():
                    continue

                try_exec: str = first_value("TryExec")
                if try_exec and not self._is_runnable(try_exec):
                    continue

                desktop_entry: _DesktopEntry = {
                    "name_values": values("Name"),
                    "generic_name_values": values("GenericName"),
                    "exec_line": first_value("Exec"),
                    "name_text": first_value("Name"),
                    "generic_name_text": first_value("GenericName"),
                }
                yield desktop_file, desktop_entry

    @staticmethod
    def _is_runnable(executable: str) -> bool:
        if not executable:
            return False
        if "/" in executable:
            executable_path: Path = Path(executable).expanduser()
            return executable_path.is_file() and os.access(executable_path, os.X_OK)
        return shutil.which(executable) is not None

    @staticmethod
    def parse_exec(exec_line: str, app_name: str = "") -> list[str]:
        try:
            tokens: list[str] = shlex.split(exec_line, posix=True)
        except ValueError:
            return []

        while tokens and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", tokens[0]):
            tokens.pop(0)
        if tokens and tokens[0] == "env":
            tokens.pop(0)
            while tokens and (
                re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", tokens[0])
                or tokens[0].startswith("-")
            ):
                tokens.pop(0)
        if not tokens:
            return []

        executable: str = str(Path(tokens[0].strip().strip('"').strip("'")).expanduser())
        arguments: list[str] = []
        for token in tokens[1:]:
            if token == "%c":
                if app_name:
                    arguments.append(app_name)
                continue
            cleaned: str = _FIELD_CODE.sub("", token)
            if cleaned == token and token not in {"%f", "%F", "%u", "%U", "%i", "%k", "%%"}:
                arguments.append(token)
            elif cleaned and not cleaned.endswith("="):
                arguments.append(cleaned)

        return [executable, *arguments] if executable else []

    def get_executables(self) -> list[str]:
        """Совместимость со старым интерфейсом: возвращает имена установленных приложений."""
        return sorted(set(self.programs))

    def comparison(self, in_text: str) -> str:
        normalized_query: str = self._normalize(in_text)
        if not normalized_query:
            return ""

        # Шаги 2-3: русский -> латиница -> нормализация без пробелов и мусора.
        latin_readable: str = self.normalize_for_search(normalized_query)
        latin_compact: str = self._compact(latin_readable)
        compact_query: str = self._compact(normalized_query)
        query_skeleton: str = self._skeleton(normalized_query)

        exact_keys: tuple[str, ...] = (
            normalized_query,
            compact_query,
            latin_readable,
            latin_compact,
        )
        for key in exact_keys:
            exact_value: str | None = self.applications.get(key)
            if exact_value:
                return exact_value

        # Улучшение: точное имя в PATH раньше нечёткого поиска по приложениям,
        # иначе "вим" мог случайно совпасть по скелету с чужим приложением.
        if latin_compact:
            resolved: str | None = shutil.which(latin_compact)
            if resolved:
                return resolved

        # Шаг 4: ручные пути из ADD_PROGRAMM, затем /usr/share/applications.
        extra_value, extra_score = self._best_match(latin_compact, query_skeleton, self._extra_index)
        if extra_value and extra_score <= 0.34:
            return extra_value

        # Для построения индекса здесь нужен отдельный список кандидатов:
        # _application_index хранит тройки (compact, skeleton, command).
        application_value, application_score = self._best_match(
            latin_compact, query_skeleton, self._application_index
        )
        if application_value and application_score <= 0.34:
            return application_value

        # Шаг 5: каталог в /usr/share с похожим именем -> исполняемый файл внутри.
        share_candidates: list[tuple[str, str, str]] = [
            (key, skeleton, str(directory)) for key, skeleton, directory in self._share_dirs
        ]
        share_value, share_score = self._best_match(latin_compact, query_skeleton, share_candidates)
        if share_value and share_score <= 0.34:
            share_executable: str = self._executable_in_share_dir(
                Path(share_value), latin_compact, query_skeleton
            )
            if share_executable:
                return share_executable

        # Шаг 6: bin-каталоги.
        bin_value, bin_score = self._best_match(latin_compact, query_skeleton, self._bin_entries)
        if bin_value and bin_score <= 0.34:
            return bin_value

        return ""

    def start_program(self, text: str) -> bool:
        result: str = self.comparison(text)

        if not result:
            return False

        result_path: Path = Path(result)
        command: list[str]
        if result_path.is_file():
            if not os.access(result_path, os.X_OK):
                return False
            command = [result]
        else:
            command = self.parse_exec(result)
            if not command:
                return False

            executable: str = command[0]
            if "/" in executable:
                if not os.path.isfile(executable) or not os.access(executable, os.X_OK):
                    return False
            elif shutil.which(executable) is None:
                return False

        try:
            subprocess.Popen(command)
            return True
        except OSError as error:
            print("Ошибка запуска приложения:", error)
            return False
