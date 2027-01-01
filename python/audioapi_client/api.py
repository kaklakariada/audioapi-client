import itertools
import re
import sys
from pathlib import Path
from typing import Iterable, NamedTuple

import requests


class Subscription(NamedTuple):
    title: str
    targetFolder: Path
    programKey: str
    broadcastDay: str
    station: str


class DownloadTask(NamedTuple):
    subscription: Subscription
    streamId: str
    url: str
    size: int

    @property
    def local_path(self) -> Path:
        return self.subscription.targetFolder / self.streamId


def get_broadcasts(base_url: str) -> dict:
    url = f"{base_url}/broadcasts"
    r = requests.get(url)
    r.raise_for_status()
    return r.json()


def find_missing_subscriptions(broadcast_data: dict, subscriptions: list[dict[str, str]]) -> list[str]:
    """Return titles of configured subscriptions that match no broadcast (i.e. possibly outdated)."""
    available_titles = {b["title"] for day in broadcast_data for b in day["broadcasts"]}
    return [
        subscription.get("title", subscription.get("titleRegex", ""))
        for subscription in subscriptions
        if not any(matches_subscription(subscription, title) for title in available_titles)
    ]


def matches_subscription(subscription: dict[str, str], title: str) -> bool:
    if "titleRegex" in subscription and re.fullmatch(subscription["titleRegex"], title):
        return True
    return subscription.get("title") == title


def get_subscriptions(broadcast_data: dict, subscriptions: list[dict[str, str]]) -> Iterable[Subscription]:
    broadcasts_per_day = (day["broadcasts"] for day in broadcast_data)
    broadcasts = itertools.chain.from_iterable(broadcasts_per_day)

    def subscribed_broadcasts() -> Iterable[Subscription]:
        for broadcast in broadcasts:
            for subscription in subscriptions:
                if matches_subscription(subscription, broadcast["title"]):
                    yield create_subscription(broadcast, Path(subscription["targetFolder"]))
                    break

    return subscribed_broadcasts()


def create_subscription(broadcast: dict, target_folder: Path) -> Subscription:
    return Subscription(
        title=broadcast["title"],
        station=broadcast["station"],
        targetFolder=target_folder,
        broadcastDay=broadcast["broadcastDay"],
        programKey=broadcast["programKey"],
    )


def get_broadcast_detail(base_url: str, task: Subscription) -> dict:
    r = requests.get(f"{base_url}/broadcast/{task.programKey}/{task.broadcastDay}")
    r.raise_for_status()
    return r.json()


def get_streams(base_url: str, subscription: Subscription, stream_base_url: str) -> Iterable[DownloadTask]:
    detail = get_broadcast_detail(base_url, subscription)
    return (create_download_task(stream, subscription, stream_base_url) for stream in detail["streams"])


def get_size(url: str) -> int:
    r = requests.head(url)
    r.raise_for_status()
    return int(r.headers["content-length"])


def create_download_task(stream: dict, subscription: Subscription, stream_base_url: str) -> DownloadTask:
    stream_id = stream["loopStreamId"]
    url = f"{stream_base_url}?channel={subscription.station}&id={stream_id}"
    return DownloadTask(streamId=stream_id, subscription=subscription, url=url, size=get_size(url))


def get_download_tasks(
    base_url: str, stream_base_url: str, subscriptions: list[dict[str, str]]
) -> Iterable[DownloadTask]:
    broadcasts = get_broadcasts(base_url)
    for title in find_missing_subscriptions(broadcasts, subscriptions):
        print(f"WARNING: subscription '{title}' matches no broadcast, it might be outdated", file=sys.stderr)
    tasks = (get_streams(base_url, task, stream_base_url) for task in get_subscriptions(broadcasts, subscriptions))
    return itertools.chain.from_iterable(tasks)
