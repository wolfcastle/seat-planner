from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional

@dataclass(frozen=True)
class GraduateGroup:
    graduate_id: str
    name: Optional[str]
    group_size: int
    nearby_ids: List[str] = field(default_factory=list)

    @property
    def guest_count(self) -> int:
        return self.group_size

@dataclass(frozen=True)
class Table:
    table_id: str
    capacity: int
    row: Optional[int] = None
    col: Optional[int] = None
    section: Optional[str] = None

@dataclass
class VenueLayout:
    tables: List[Table]
    adjacency: Dict[str, List[str]] = field(default_factory=dict)

    def table_by_id(self, table_id: str) -> Optional[Table]:
        return next((table for table in self.tables if table.table_id == table_id), None)

    def neighbors(self, table_id: str) -> List[str]:
        return self.adjacency.get(table_id, [])

    @classmethod
    def from_tables(cls, tables: Iterable[Table]) -> "VenueLayout":
        return cls(tables=list(tables))
