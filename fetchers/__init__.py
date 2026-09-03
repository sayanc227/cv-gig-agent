from .base import JobItem, BaseFetcher
from .upwork_rss import UpworkRSSFetcher
from .remoteok import RemoteOKFetcher
from .jobicy import JobicyFetcher
from .weworkremotely import WeWorkRemotelyFetcher
from .reddit_freelance import RedditFreelanceFetcher

ALL_FETCHERS = [
    UpworkRSSFetcher,
    RemoteOKFetcher,
    JobicyFetcher,
    WeWorkRemotelyFetcher,
    RedditFreelanceFetcher,
]

__all__ = [
    "JobItem",
    "BaseFetcher",
    "UpworkRSSFetcher",
    "RemoteOKFetcher",
    "JobicyFetcher",
    "WeWorkRemotelyFetcher",
    "RedditFreelanceFetcher",
    "ALL_FETCHERS"
]
