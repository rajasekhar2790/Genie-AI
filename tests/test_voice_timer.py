from unittest.mock import Mock
from genie.voice_timer import VoiceTimer


def test_local_timer_expiry():
    announce, schedule, clock = Mock(), Mock(), Mock(return_value=10)
    timer = VoiceTimer(announce, clock, schedule)
    assert timer.handle("Set a timer for five minutes.") == "Timer set for 5 minutes."
    assert schedule.call_args.args[0] == 300
    schedule.return_value.start.assert_called_once()
    clock.return_value = 70
    assert timer.handle("timer status") == "240 seconds remaining."
    assert "already running" in timer.handle("start timer for 1 hour")
    schedule.call_args.args[1]()
    announce.assert_called_once_with("Time is up.")
    assert timer.handle("timer status") == "No timer is running."


def test_cancelled_callback_cannot_expire_replacement():
    schedule = Mock(side_effect=[Mock(), Mock()])
    announce = Mock()
    timer = VoiceTimer(announce, schedule=schedule)
    timer.handle("set timer for 1 second")
    old = schedule.call_args.args[1]
    assert timer.handle("cancel timer") == "Timer cancelled."
    timer.handle("start timer for 2 hours")
    old()
    announce.assert_not_called()
    assert "remaining" in timer.handle("timer status")


def test_invalid_and_unrelated_commands():
    schedule = Mock()
    timer = VoiceTimer(Mock(), schedule=schedule)
    assert timer.handle("what time is it") is None
    for duration in ("0 minutes", "25 hours", "-1 second", "many days"):
        assert timer.handle("set a timer for " + duration)
    schedule.assert_not_called()
