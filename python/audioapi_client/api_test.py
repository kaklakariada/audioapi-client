from pathlib import Path

from audioapi_client.api import DownloadTask, Subscription, find_missing_subscriptions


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
