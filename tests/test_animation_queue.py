import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.animation.queue import AnimationQueue
from app.animation.manager import AnimationManager
from app.dictionary.gesture_dictionary import GestureDictionary

def test_set_glosses():
    d = GestureDictionary()
    d.add_sign("HELLO", "hello.mp4", [])
    manager = AnimationManager(d)
    q = AnimationQueue(manager)
    q.set_glosses(["HELLO"])
    assert len(q.items) == 1
    assert q.items[0].word == "HELLO"

def test_play_next():
    d = GestureDictionary()
    manager = AnimationManager(d)
    q = AnimationQueue(manager)
    q.set_glosses(["A", "B"])
    q.play()
    assert q.is_playing
    q.next()
    assert q.current_index == 1

def test_pause_resume():
    manager = AnimationManager(GestureDictionary())
    q = AnimationQueue(manager)
    q.set_glosses(["A"])
    q.play()
    q.pause()
    assert not q.is_playing
    q.resume()
    assert q.is_playing

def test_stop_resets():
    manager = AnimationManager(GestureDictionary())
    q = AnimationQueue(manager)
    q.set_glosses(["A", "B"])
    q.play()
    q.next()
    q.stop()
    assert not q.is_playing
    assert q.current_index == 0

def test_previous():
    manager = AnimationManager(GestureDictionary())
    q = AnimationQueue(manager)
    q.set_glosses(["A", "B"])
    q.current_index = 1
    q.previous()
    assert q.current_index == 0

def test_empty_queue():
    manager = AnimationManager(GestureDictionary())
    q = AnimationQueue(manager)
    q.play()
    assert not q.is_playing

def test_speed_setting():
    manager = AnimationManager(GestureDictionary())
    q = AnimationQueue(manager)
    q.set_speed(1.5)
    assert q.speed == 1.5

def test_progress_property():
    manager = AnimationManager(GestureDictionary())
    q = AnimationQueue(manager)
    q.set_glosses(["A", "B", "C", "D"])
    q.current_index = 2
    assert q.progress == 0.5
