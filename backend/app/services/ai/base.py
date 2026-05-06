from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class AnalysisResult:
    name: str
    category: str           # food | place
    location_city: str
    location_country: str
    description: str
    tags: list[str] = field(default_factory=list)


class AIProvider(ABC):
    @abstractmethod
    def analyze(self, caption: str, metadata: dict) -> AnalysisResult:
        """
        Analyze caption and metadata from a social media post.
        metadata keys: title, uploader, hashtags
        """
        ...
