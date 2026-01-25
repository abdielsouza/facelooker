from dataclasses import dataclass, field
from typing import List, Dict, Any
from datetime import datetime

@dataclass
class FaceMotionData:
    position: str
    motions: List[str]
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class FaceMetrics:
    yaw: float = 0.0
    pitch: float = 0.0
    face_pose: str = "unknown"