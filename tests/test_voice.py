from datetime import datetime
from genie.voice_logic import redact_sensitive, strip_wake, local_intent
from genie import voice


def test_voice_redaction_catches_sensitive_values(monkeypatch):
    monkeypatch.setenv('DEMO_API_KEY','zzzz-my-own-key-value-123')
    cases = [
        'my password: hunter2!',
        'Your OTP is 482913',
        'card 4111 1111 1111 1111',
        'key nvapi-AbCdEfGhIjKlMnOpQrStUvWx12',
        'env zzzz-my-own-key-value-123',
    ]
    for raw in cases:
        assert '[hidden]' in redact_sensitive(raw)
    assert redact_sensitive('meeting at 10:30 on 12 March') == 'meeting at 10:30 on 12 March'


def test_wake_word_and_fuzzy_transcription():
    assert strip_wake('Hey Genie, check my calendar') == (True,'check my calendar')
    assert strip_wake('Genie') == (True,'')
    assert strip_wake('Geni check CPU', 'genie')[0]
    assert not strip_wake('check CPU', 'genie')[0]


def test_instant_intents_are_model_free():
    fixed=datetime(2026,12,12,13,58)
    assert local_intent('what time is it',fixed)=='It is 1:58 PM.'
    assert 'Saturday, December 12, 2026' in local_intent('what day is it',fixed)
    assert local_intent('who are you',fixed).startswith('I am Genie')
    assert local_intent('explain kubernetes',fixed) is None


def test_voice_heartbeat_status(monkeypatch):
    monkeypatch.setenv('GENIE_VOICE_ENABLED','true')
    voice.heartbeat('test-client','0.6.0','genie','tiny.en')
    s=voice.status()
    assert s['connected'] is True
    assert s['wake_word']=='genie'
    assert s['privacy'].startswith('local')
