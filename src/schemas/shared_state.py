"""
Shared pipeline state dataclass.
Passed between orchestration stages to track progress.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime


@dataclass
class PipelineState:
    session_id:      str
    phase:           str              = "idle"        # idle|running|approval|final
    revision_count:  int              = 0
    agent_statuses:  Dict[str, str]   = field(default_factory=dict)  # agent_name -> run|done|error
    concepts:        List[Dict]       = field(default_factory=list)
    approved_ids:    List[str]        = field(default_factory=list)
    final_package:   Optional[Dict]   = None
    started_at:      datetime         = field(default_factory=datetime.utcnow)
    completed_at:    Optional[datetime] = None
    error:           Optional[str]    = None

    def mark_agent(self, name: str, status: str):
        self.agent_statuses[name] = status

    def duration_seconds(self) -> float:
        end = self.completed_at or datetime.utcnow()
        return (end - self.started_at).total_seconds()
