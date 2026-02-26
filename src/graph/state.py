import json
from typing import TypedDict, Optional, List

class CalendarState(TypedDict):
    topic: str
    strategy: Optional[str]
    draft: Optional[str]
    graphics: Optional[str]
    seo: Optional[str]
    is_approved: bool