# Анджелла

Локальный голосовой ассистент на русском языке. Проект содержит небольшой фреймворк обработки текстовых высказываний с обработчиками-декораторами, а также адаптеры для Vosk, Silero TTS и локальной LLM через Ollama.

## Возможности

- обработчики высказываний через декоратор `utterance`;
- нечёткое сопоставление фраз через RapidFuzz;
- точные фразы, псевдонимы и префиксы с извлечением остатка текста;
- распознавание речи через Vosk и sounddevice;
- консольный режим ввода для отладки;
- пример обработчика времени;
- обработчики поиска в интернете, таймера, музыки, приложений, погоды и Википедии;
- готовые ответы на small talk;
- резервный ответ через локальную Ollama-модель;
- адаптеры распознавания Vosk и озвучивания Silero TTS;
- опциональный 2D-аватар LivLiv.
- автоматическая установка настроенных Vosk/Ollama-моделей и инициализация Silero.

## Требования

- Python 3.14 или новее;
- зависимости проекта из `pyproject.toml`;
- для голосового режима: модели и устройства Vosk/Silero;
- для Ollama fallback: установленная Ollama и доступная модель.

## Установка

Рекомендуемый способ — `uv`:

```bash
uv sync
```

После установки запустите консольную демонстрацию:

```bash
uv run angela-voice-assistant
```

По умолчанию приложение использует микрофон. Для отладочного консольного ввода:

```bash
ANGELA_INPUT_MODE=console uv run angela-voice-assistant
```

Точка входа также доступна как модуль:

```bash
uv run python -m angela_voice_assistant
```

## Структура

```text
src/angela_voice_assistant/
├── core/
│   ├── app.py
│   ├── context.py
│   ├── decorators.py
│   ├── matching.py
│   ├── models.py
│   ├── registry.py
│   └── router.py
├── handlers/
├── adapters/
├── 2D_avatar/
├── config.py
└── __main__.py
```

Пакет `core` не должен импортировать конкретные реализации Vosk или Silero. Внешние сервисы подключаются через адаптеры.

## Добавление обработчика

Обработчик помещается в модуль пакета `handlers` и отмечается декоратором:

```python
from angela_voice_assistant.core.context import ConversationContext
from angela_voice_assistant.core.decorators import utterance


@utterance("который час", aliases=("сколько времени",))
def tell_time(context: ConversationContext) -> None:
    context.say("Сейчас десять часов.")
```

Для фраз-префиксов остаток высказывания доступен через `context.postfix`:

```python
@utterance(prefixes=("найди в интернете",))
def search(context: ConversationContext) -> None:
    query = context.postfix
```

Новый модуль нужно добавить в `application.include_modules(...)` в `__main__.py`.

## Конфигурация

Основные параметры находятся в `src/angela_voice_assistant/config.py`:

- `default_threshold` — порог сопоставления по умолчанию;
- `ambiguity_gap` — допустимая разница score при выборе обработчика;
- `console_prompt` — приглашение консольного ввода;
- `music_path` — каталог локальной музыки;
- `program_path` — каталог исполняемых приложений;
- `llm_model` — имя Ollama-модели;
- `avatar_enabled` — включение 2D-аватара;
- `avatar_browser` — браузер аватара;
- `avatar_model_path` — необязательный путь к модели LivLiv.
- `auto_install_models` — запуск установки моделей при старте;
- `vosk_model_path` / `vosk_model_url` — локальный путь и источник модели Vosk;
- `silero_auto_install` — инициализация Silero для загрузки модели.
- `input_mode` — `voice` или `console`;
- `vosk_sample_rate` — частота микрофона;
- `vosk_microphone_device` — устройство sounddevice или `None`.

Чтобы пропустить установку в особом окружении, задайте
`ANGELA_SKIP_MODEL_INSTALL=1`.

Для запуска аватара включите `avatar_enabled` и выполните запуск:

```python
avatar_enabled = True
```

Аватар использует локальный HTTP-сервер, Silero TTS для создания WAV-файла и выбранный браузер.

Если аватар отключён, ответы синтезируются через Silero TTS и воспроизводятся через `sounddevice`; текст также выводится в консоль.

## Файл окружения

Настройки запуска голосового ввода находятся в `.env`. Шаблон доступен как
`.env.example`. Основные параметры:

- `ANGELA_INPUT_MODE=voice`;
- `ANGELA_VOSK_MODEL_PATH`;
- `ANGELA_VOSK_SAMPLE_RATE`;
- `ANGELA_VOSK_MICROPHONE_DEVICE`;
- `ANGELA_AUTO_INSTALL_MODELS`;
- `ANGELA_AVATAR_ENABLED`.

## Примеры команд

- «который час»;
- «найди в интернете Python»;
- «поставь таймер на 5 минут»;
- «пауза»;
- «какая погода»;
- «расскажи о космосе»;
- «привет».

Для выхода в консольном режиме введите `exit` или `выход`.

## Голосовые адаптеры

Адаптеры находятся в `src/angela_voice_assistant/adapters/`:

- `vosk_recognizer.py` — финальные текстовые результаты Vosk;
- `torch_tts.py` — синтез речи через PyTorch/torch.hub (модель загружается автоматически);
- `ollama_llm.py` — резервные ответы через Ollama.

Консольный режим является базовым и не требует запуска микрофона или моделей.

## Разработка

Проверка синтаксиса всех модулей:

```bash
python -m compileall -q src/angela_voice_assistant
```
