from .base import JobItem, BaseFetcher, WorkType, canonicalize_url, extract_domain
from .upwork_rss import UpworkRSSFetcher
from .reddit_freelance import RedditFreelanceFetcher
from .remoteok import RemoteOKFetcher
from .jobicy import JobicyFetcher
from .weworkremotely import WeWorkRemotelyFetcher
from .meta_discovery import MetaDiscoveryFetcher
from .ai_data_sources import AIDataSourcesFetcher

ALL_FETCHERS = [
    UpworkRSSFetcher,
    RedditFreelanceFetcher,
    RemoteOKFetcher,
    JobicyFetcher,
    WeWorkRemotelyFetcher,
    MetaDiscoveryFetcher,
    AIDataSourcesFetcher,
]

__all__ = [
    "JobItem",
    "BaseFetcher",
    "WorkType",
    "canonicalize_url",
    "extract_domain",
    "UpworkRSSFetcher",
    "RedditFreelanceFetcher",
    "RemoteOKFetcher",
    "JobicyFetcher",
    "WeWorkRemotelyFetcher",
    "MetaDiscoveryFetcher",
    "AIDataSourcesFetcher",
    "ALL_FETCHERS",
]
