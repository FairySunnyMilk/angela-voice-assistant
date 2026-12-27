"""Local desktop/browser client for a LivLiv 2D avatar.

The server binds only to 127.0.0.1. Python can enqueue WAV/other audio clips
with AvatarClient.say(); the browser plays them and drives the avatar's lip sync.
"""

from __future__ import annotations

import base64
import ctypes
import ctypes.util
import json
import mimetypes
import secrets
import shutil
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import webbrowser
from collections import deque
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Self

from loguru import logger

from angela_voice_assistant.logging import setup_logging

MAX_AUDIO_BYTES = 16 * 1024 * 1024
WEB_ROOT = Path(__file__).resolve().parent / "web"


class _X11MouseTracker:
    """Poll the global pointer through Xlib without spawning helper processes."""

    def __init__(self) -> None:
        library_name = ctypes.util.find_library("X11")
        if not library_name:
            raise RuntimeError("libX11 is unavailable")

        self._x11 = ctypes.CDLL(library_name)
        self._x11.XInitThreads()
        self._x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
        self._x11.XOpenDisplay.restype = ctypes.c_void_p
        self._x11.XDefaultScreen.argtypes = [ctypes.c_void_p]
        self._x11.XDefaultScreen.restype = ctypes.c_int
        self._x11.XRootWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]
        self._x11.XRootWindow.restype = ctypes.c_ulong
        self._x11.XDisplayWidth.argtypes = [ctypes.c_void_p, ctypes.c_int]
        self._x11.XDisplayWidth.restype = ctypes.c_int
        self._x11.XDisplayHeight.argtypes = [ctypes.c_void_p, ctypes.c_int]
        self._x11.XDisplayHeight.restype = ctypes.c_int
        self._x11.XQueryPointer.argtypes = [
            ctypes.c_void_p,
            ctypes.c_ulong,
            ctypes.POINTER(ctypes.c_ulong),
            ctypes.POINTER(ctypes.c_ulong),
            ctypes.POINTER(ctypes.c_int),
            ctypes.POINTER(ctypes.c_int),
            ctypes.POINTER(ctypes.c_int),
            ctypes.POINTER(ctypes.c_int),
            ctypes.POINTER(ctypes.c_uint),
        ]
        self._x11.XQueryPointer.restype = ctypes.c_int
        self._x11.XCloseDisplay.argtypes = [ctypes.c_void_p]
        self._x11.XCloseDisplay.restype = ctypes.c_int

        self._display = self._x11.XOpenDisplay(None)
        if not self._display:
            raise RuntimeError("cannot connect to the X11 display")

        screen = self._x11.XDefaultScreen(self._display)
        self._root = self._x11.XRootWindow(self._display, screen)
        self.screen_width = max(1, self._x11.XDisplayWidth(self._display, screen))
        self.screen_height = max(1, self._x11.XDisplayHeight(self._display, screen))
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._position: tuple[int, int] | None = None
        self._thread = threading.Thread(target=self._poll, name="avatar-mouse", daemon=True)
        self._thread.start()

    def _poll(self) -> None:
        root_return = ctypes.c_ulong()
        child_return = ctypes.c_ulong()
        root_x = ctypes.c_int()
        root_y = ctypes.c_int()
        win_x = ctypes.c_int()
        win_y = ctypes.c_int()
        mask = ctypes.c_uint()

        while not self._stop.is_set():
            found = self._x11.XQueryPointer(
                self._display,
                self._root,
                ctypes.byref(root_return),
                ctypes.byref(child_return),
                ctypes.byref(root_x),
                ctypes.byref(root_y),
                ctypes.byref(win_x),
                ctypes.byref(win_y),
                ctypes.byref(mask),
            )
            if found:
                with self._lock:
                    self._position = (root_x.value, root_y.value)
            self._stop.wait(1 / 30)

    def position(self) -> tuple[int, int] | None:
        with self._lock:
            return self._position

    def close(self) -> None:
        self._stop.set()
        self._thread.join(timeout=1)
        if self._display:
            self._x11.XCloseDisplay(self._display)
            self._display = None


class _AvatarServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(
        self,
        token: str,
        model_path: str | Path | None = None,
        mouse_tracker: _X11MouseTracker | None = None,
        window_bounds: tuple[int, int, int, int] = (40, 40, 420, 520),
    ):
        self.token = token
        self.mouse_tracker = mouse_tracker
        self.window_bounds = window_bounds
        self.model_path: Path | None = None
        self.model_is_directory = False
        self.avatar_url: str | None = None
        if model_path:
            candidate = Path(model_path).expanduser().resolve()
            if candidate.is_dir():
                if not (candidate / "model.json").is_file():
                    raise ValueError(f"avatar directory has no model.json: {candidate}")
                self.model_path = candidate
                self.model_is_directory = True
                self.avatar_url = "/configured-avatar/"
            elif candidate.is_file() and candidate.suffix.lower() in {".livliv", ".zip"}:
                self.model_path = candidate
                suffix = candidate.suffix.lower()
                self.avatar_url = f"/configured-avatar{suffix}"
            else:
                raise ValueError("AVATAR_MODEL_PATH must be a .livliv/.zip file or a folder with model.json")

        self.pending_audio: deque[dict[str, str]] = deque()
        self.queue_lock = threading.Lock()
        self.speech_events: dict[str, threading.Event] = {}
        self.events_lock = threading.Lock()
        root = str(WEB_ROOT)

        class RequestHandler(SimpleHTTPRequestHandler):
            server_version = "AngelaAvatar/1.0"

            def __init__(self, *args: Any, **kwargs: Any):
                super().__init__(*args, directory=root, **kwargs)

            def log_message(self, format: str, *args: Any) -> None:
                pass

            def _authorized(self, query: dict[str, list[str]]) -> bool:
                supplied = query.get("token", [""])[0]
                return secrets.compare_digest(supplied, self.server.token)

            def _json(self, status: int, value: object) -> None:
                payload = json.dumps(value, ensure_ascii=False).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(payload)

            def _send_model_file(self, path: Path) -> None:
                if not path.is_file():
                    self._json(404, {"error": "model file not found"})
                    return
                payload = path.read_bytes()
                content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(payload)

            def do_GET(self) -> None:
                parsed = urllib.parse.urlsplit(self.path)
                query = urllib.parse.parse_qs(parsed.query)

                if self.server.model_path is not None and parsed.path.startswith("/configured-avatar"):
                    if not self.server.model_is_directory:
                        if parsed.path == self.server.avatar_url:
                            self._send_model_file(self.server.model_path)
                        else:
                            self._json(404, {"error": "model file not found"})
                        return

                    root = self.server.model_path
                    relative = urllib.parse.unquote(parsed.path[len("/configured-avatar"):]).lstrip("/")
                    target = (root / relative).resolve()
                    try:
                        target.relative_to(root)
                    except ValueError:
                        self._json(403, {"error": "invalid model path"})
                        return
                    if target.is_dir():
                        self._json(404, {"error": "model directory listing is disabled"})
                    else:
                        self._send_model_file(target)
                    return

                if parsed.path == "/api/mouse":
                    if not self._authorized(query):
                        self._json(403, {"error": "forbidden"})
                        return
                    point = self.server.mouse_tracker.position() if self.server.mouse_tracker else None
                    if point is None:
                        self.send_response(204)
                        self.send_header("Cache-Control", "no-store")
                        self.end_headers()
                        return
                    mouse_x, mouse_y = point
                    window_x, window_y, width, height = self.server.window_bounds
                    screen_width = self.server.mouse_tracker.screen_width
                    screen_height = self.server.mouse_tracker.screen_height
                    center_x = window_x + width / 2
                    center_y = window_y + height / 2

                    def normalize(value: float, center: float, extent: int) -> float:
                        distance = value - center
                        available = center if distance < 0 else extent - center
                        return max(-1.0, min(1.0, distance / max(available, 1)))

                    look_x = normalize(mouse_x, center_x, screen_width)
                    look_y = normalize(screen_height - mouse_y, screen_height - center_y, screen_height)
                    self._json(200, {"x": look_x, "y": look_y})
                    return

                if parsed.path == "/api/next":
                    if not self._authorized(query):
                        self._json(403, {"error": "forbidden"})
                        return
                    with self.server.queue_lock:
                        item = self.server.pending_audio.popleft() if self.server.pending_audio else None
                    if item is None:
                        self.send_response(204)
                        self.send_header("Cache-Control", "no-store")
                        self.end_headers()
                    else:
                        self._json(200, item)
                    return

                if parsed.path.startswith("/api/"):
                    self._json(404, {"error": "not found"})
                    return

                self.path = parsed.path or "/"
                super().do_GET()

            def do_POST(self) -> None:
                parsed = urllib.parse.urlsplit(self.path)
                query = urllib.parse.parse_qs(parsed.query)

                if parsed.path == "/api/done":
                    if not self._authorized(query):
                        self._json(403, {"error": "forbidden"})
                        return
                    item_id = query.get("id", [""])[0]
                    with self.server.events_lock:
                        event = self.server.speech_events.get(item_id)
                    if event is not None:
                        event.set()
                    self._json(200, {"acknowledged": event is not None})
                    return

                if parsed.path != "/api/say":
                    self._json(404, {"error": "not found"})
                    return
                if not self._authorized(query):
                    self._json(403, {"error": "forbidden"})
                    return

                content_type = self.headers.get_content_type()
                if not content_type.startswith("audio/"):
                    self._json(415, {"error": "send an audio file"})
                    return

                try:
                    length = int(self.headers.get("Content-Length", "0"))
                except ValueError:
                    length = 0
                if length <= 0 or length > MAX_AUDIO_BYTES:
                    self._json(413, {"error": f"audio must be 1..{MAX_AUDIO_BYTES // (1024 * 1024)} MiB"})
                    return

                audio = self.rfile.read(length)
                if len(audio) != length:
                    self._json(400, {"error": "incomplete audio body"})
                    return

                text = query.get("text", [""])[0][:2000]
                should_wait = query.get("wait", ["1"])[0] != "0"
                item_id = uuid.uuid4().hex
                item = {
                    "id": item_id,
                    "audio": base64.b64encode(audio).decode("ascii"),
                    "text": text,
                    "mime": content_type,
                }
                if should_wait:
                    with self.server.events_lock:
                        self.server.speech_events[item_id] = threading.Event()
                with self.server.queue_lock:
                    self.server.pending_audio.append(item)
                self._json(202, {"queued": True, "id": item_id})

        super().__init__(("127.0.0.1", 0), RequestHandler)


class AvatarClient:
    """Starts the local avatar page and sends it speech clips.

    Example::

        avatar = AvatarClient()
        avatar.say("cache/reply.wav", "Здравствуйте!")
        avatar.close()

    The browser must be left open. Click “Включить звук” once before the first
    clip so the browser allows audio playback.
    """

    def __init__(
        self,
        *,
        launch_browser: bool = True,
        browser: str = "chromium",
        width: int = 420,
        height: int = 520,
        x: int = 40,
        y: int = 40,
        borderless: bool = True,
        always_on_top: bool = False,
        track_mouse: bool = False,
        avatar_only: bool = False,
        model_path: str | Path | None = None,
    ):
        if width < 160 or height < 160:
            raise ValueError("avatar window width and height must be at least 160 pixels")

        self.width = width
        self.height = height
        self.x = x
        self.y = y
        self.borderless = borderless
        self.always_on_top = always_on_top
        self.token = secrets.token_urlsafe(32)
        self.server = _AvatarServer(
            self.token,
            model_path=model_path,
            window_bounds=(x, y, width, height),
        )
        self.mouse_tracker: _X11MouseTracker | None = None
        if track_mouse:
            try:
                self.mouse_tracker = _X11MouseTracker()
            except (OSError, RuntimeError) as error:
                logger.warning(
                    "Глобальное отслеживание мыши недоступно; оставлено слежение в окне: {}",
                    error,
                )
        self.server.mouse_tracker = self.mouse_tracker
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base_url = f"http://127.0.0.1:{self.server.server_port}"
        page_query = {
            "token": self.token,
            "display": "avatar" if avatar_only else "full",
            "mouse_tracking": "1" if track_mouse else "0",
        }
        if self.server.avatar_url:
            page_query["model"] = self.server.avatar_url
        query = urllib.parse.urlencode(page_query)
        self.url = f"{self.base_url}/?{query}"
        self.browser_process: subprocess.Popen[bytes] | None = None
        self._browser_profile: tempfile.TemporaryDirectory[str] | None = None
        self._closed = False

        if launch_browser:
            self._open_browser(browser)

    def _open_browser(self, browser: str) -> None:
        executable = shutil.which(browser) or (browser if Path(browser).is_file() else None)

        if executable and Path(executable).name != "firefox":
            try:
                self._browser_profile = tempfile.TemporaryDirectory(prefix="angela-avatar-chromium-")
                self.browser_process = subprocess.Popen(
                    [
                        executable,
                        f"--app={self.url}",
                        f"--window-size={self.width},{self.height}",
                        f"--window-position={self.x},{self.y}",
                        "--autoplay-policy=no-user-gesture-required",
                        "--force-device-scale-factor=1",
                        "--class=AngellaAvatar",
                        "--no-first-run",
                        f"--user-data-dir={self._browser_profile.name}",
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                threading.Thread(target=self._apply_x11_window_policy, daemon=True).start()
                return
            except OSError as error:
                if self._browser_profile is not None:
                    self._browser_profile.cleanup()
                    self._browser_profile = None
                logger.exception("Не удалось запустить браузер {}: {}", browser, error)

        logger.warning(
            "Не найден Chromium-браузер '{}'. Открой вручную: {}. "
            "Размер и положение окна задаются гарантированно только в Chromium app mode.",
            browser,
            self.url,
        )
        webbrowser.open(self.url)

    def _apply_x11_window_policy(self) -> None:
        """Lock geometry and optionally remove decorations under X11/Xfce."""
        wmctrl = shutil.which("wmctrl")
        xprop = shutil.which("xprop")
        if not wmctrl or not self.browser_process:
            return

        deadline = time.monotonic() + 8
        while time.monotonic() < deadline and self.browser_process.poll() is None:
            try:
                result = subprocess.run(
                    [wmctrl, "-lpGx"],
                    capture_output=True,
                    text=True,
                    timeout=1,
                    check=False,
                )
            except (OSError, subprocess.TimeoutExpired):
                return

            window_id = None
            for line in result.stdout.splitlines():
                fields = line.split(maxsplit=8)
                if (
                    len(fields) >= 3
                    and (
                        fields[2] == str(self.browser_process.pid)
                        or "angellaavatar" in line.casefold()
                    )
                ):
                    window_id = fields[0]
                    break

            if window_id:
                # Motif flags: functions + decorations; allow move/close, but not resize/maximize.
                if xprop:
                    decorations = 0 if self.borderless else 1
                    try:
                        subprocess.run(
                            [
                                xprop,
                                "-id", window_id,
                                "-f", "_MOTIF_WM_HINTS", "32c",
                                "-set", "_MOTIF_WM_HINTS", f"3, 36, {decorations}, 0, 0",
                            ],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            timeout=1,
                            check=False,
                        )
                    except (OSError, subprocess.TimeoutExpired):
                        pass

                try:
                    subprocess.run(
                        [wmctrl, "-ir", window_id, "-e", f"0,{self.x},{self.y},{self.width},{self.height}"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        timeout=1,
                        check=False,
                    )
                    state_action = "add" if self.always_on_top else "remove"
                    subprocess.run(
                        [wmctrl, "-ir", window_id, "-b", f"{state_action},above"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        timeout=1,
                        check=False,
                    )
                except (OSError, subprocess.TimeoutExpired):
                    pass
                return

            time.sleep(0.1)

    def say(
        self,
        audio_path: str | Path,
        text: str = "",
        *,
        wait: bool = True,
        timeout: float = 120,
    ) -> None:
        """Play an audio file through the avatar, optionally waiting for playback.

        Waiting is enabled by default so a caller such as TTS can pause
        microphone recognition until the browser has finished speaking.
        """
        if self.browser_process is not None and self.browser_process.poll() is not None:
            raise RuntimeError("avatar window was closed")

        path = Path(audio_path).expanduser().resolve()
        if not path.is_file():
            raise FileNotFoundError(path)

        size = path.stat().st_size
        if size <= 0 or size > MAX_AUDIO_BYTES:
            raise ValueError(f"audio must be 1..{MAX_AUDIO_BYTES // (1024 * 1024)} MiB")

        content_type = mimetypes.guess_type(path.name)[0] or "audio/wav"
        if not content_type.startswith("audio/"):
            content_type = "audio/wav"
        query = urllib.parse.urlencode({
            "token": self.token,
            "text": text,
            "wait": "1" if wait else "0",
        })
        request = urllib.request.Request(
            f"{self.base_url}/api/say?{query}",
            data=path.read_bytes(),
            headers={"Content-Type": content_type},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                if response.status != 202:
                    raise RuntimeError(f"avatar server returned HTTP {response.status}")
                item_id = json.loads(response.read().decode("utf-8"))["id"]
        except urllib.error.URLError as error:
            raise RuntimeError("could not send speech to the avatar window") from error

        if not wait:
            return

        with self.server.events_lock:
            event = self.server.speech_events.get(item_id)
        if event is None:
            raise RuntimeError("avatar playback acknowledgement was lost")
        if not event.wait(timeout):
            with self.server.events_lock:
                self.server.speech_events.pop(item_id, None)
            raise TimeoutError(
                "avatar did not confirm playback; check that its window is open "
                "and that 'Включить звук' was clicked"
            )
        with self.server.events_lock:
            self.server.speech_events.pop(item_id, None)

    def close(self) -> None:
        """Stop the local server. It does not terminate the browser process."""
        if self._closed:
            return
        self._closed = True
        with self.server.events_lock:
            for event in self.server.speech_events.values():
                event.set()
            self.server.speech_events.clear()
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        if self.mouse_tracker is not None:
            self.mouse_tracker.close()
            self.mouse_tracker = None

        if self.browser_process is not None and self.browser_process.poll() is None:
            self.browser_process.terminate()
            try:
                self.browser_process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.browser_process.kill()
                self.browser_process.wait(timeout=2)

        if self._browser_profile is not None:
            self._browser_profile.cleanup()
            self._browser_profile = None

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()


if __name__ == "__main__":
    setup_logging()
    avatar = AvatarClient()
    logger.info("Окно 2D-аватара запущено.")
    logger.info("Локальная страница: {}", avatar.url)
    logger.info("Для завершения нажмите Ctrl+C в этом терминале.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        avatar.close()
