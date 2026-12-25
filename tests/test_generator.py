import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "generator"))
from generate_logs import generate


def test_same_seed_same_output():
    assert generate(seed=42) == generate(seed=42)


def test_all_labels_present():
    labels = {event["label"] for event in generate()}
    assert labels == {"normal", "brute_force", "idor_probe"}


def test_timestamps_never_go_backwards():
    times = [event["timestamp"] for event in generate()]
    assert times == sorted(times)          # TODO 1: the same list, sorted


def test_idor_targets_other_users():
    for event in generate():
        if event["label"] == "idor_probe":
            assert event["user_id"] != event["resource_owner_id"]           # TODO 2: logged-in user differs from owner