"""Single in-memory countdown for the long-running desktop companion."""
import math
import re
import threading
import time

_START = re.compile(
    r"(?:set|start) (?:a |the )?timer for ([a-z]+|[0-9]{1,5}) (second|minute|hour)s?"
)
_NUMBERS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
_HELP = "Say set a timer for 5 minutes, timer status, or cancel timer."


class VoiceTimer:
    def __init__(self, announce, clock=time.monotonic, schedule=threading.Timer):
        self.announce = announce
        self.clock = clock
        self.schedule = schedule
        self.lock = threading.Lock()
        self.job = None
        self.deadline = 0

    def handle(self, text):
        command = " ".join(text.lower().strip(" .!?").split())
        with self.lock:
            if command in {"timer status", "how much time is left on my timer"}:
                if self.job is None:
                    return "No timer is running."
                left = max(0, math.ceil(self.deadline - self.clock()))
                return f"{left} second{'s' if left != 1 else ''} remaining."
            if command in {"cancel timer", "cancel the timer", "stop timer", "stop the timer"}:
                if self.job is None:
                    return "No timer is running."
                self.job.cancel()
                self.job = None
                return "Timer cancelled."
            match = _START.fullmatch(command)
            if not match:
                if re.match(r"(?:set|start) (?:a |the )?timer\b", command):
                    return _HELP
                return None
            value, unit = match.groups()
            if value.isdigit():
                count = int(value)
            elif value in _NUMBERS:
                count = _NUMBERS.index(value)
            else:
                return _HELP
            seconds = count * {"second": 1, "minute": 60, "hour": 3600}[unit]
            if not 1 <= seconds <= 86400:
                return "Choose a duration from one second to 24 hours."
            if self.job is not None:
                return "A timer is already running. Cancel it before starting another."

            def finish():
                with self.lock:
                    if self.job is job:
                        self.job = None
                        self.announce("Time is up.")

            job = self.schedule(seconds, finish)
            job.daemon = True
            self.deadline = self.clock() + seconds
            self.job = job
            job.start()
            return f"Timer set for {count} {unit}{'s' if count != 1 else ''}."
