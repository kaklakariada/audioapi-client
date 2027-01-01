from pathlib import Path

from audioapi_client.api import (
    DownloadTask,
    Subscription,
    find_missing_subscriptions,
    get_subscriptions,
)


def test_download_task_local_file():
    subscription = Subscription(
        title="title", programKey="progKey", broadcastDay="day", station="station", targetFolder=Path("path")
    )
    task = DownloadTask(subscription=subscription, streamId="stream", url="url", size=5)
    assert Path("path/stream") == task.local_path


def test_find_missing_subscriptions():
    data = [{"broadcasts": [{"title": "A"}]}, {"broadcasts": [{"title": "B"}]}]
    subscriptions = [{"title": "A", "targetFolder": "a"}, {"title": "C", "targetFolder": "c"}]
    assert find_missing_subscriptions(data, subscriptions) == ["C"]


def test_title_regex_subscription_matches_multiple_broadcast_titles():
    data = [
        {
            "broadcasts": [
                {
                    "title": "title3 :",
                    "station": "station",
                    "broadcastDay": "2025-01-01",
                    "programKey": "prog",
                },
                {
                    "title": "title3",
                    "station": "station",
                    "broadcastDay": "2025-01-02",
                    "programKey": "prog",
                },
            ]
        }
    ]
    subscriptions = [{"titleRegex": r"title3\s*:?", "targetFolder": "path3"}]

    matches = list(get_subscriptions(data, subscriptions))

    assert [match.title for match in matches] == ["title3 :", "title3"]
    assert [match.targetFolder for match in matches] == [Path("path3"), Path("path3")]
    assert find_missing_subscriptions(data, subscriptions) == [""]
