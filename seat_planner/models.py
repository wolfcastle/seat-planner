from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional

@dataclass(frozen=True)
class GraduateGroup:
    graduate_id: str
    name: Optional[str]
    group_size: int
    nearby_ids: List[str] = field(default_factory=list)
    must_sit_together_ids: List[str] = field(default_factory=list)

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
        tables_list = list(tables)
        adjacency = cls._build_adjacency(tables_list)
        return cls(tables=tables_list, adjacency=adjacency)

    @staticmethod
    def _build_adjacency(tables: List[Table]) -> Dict[str, List[str]]:
        adjacency: Dict[str, List[str]] = {}
        # Build adjacency based on row/col if available
        for table in tables:
            if table.row is not None and table.col is not None:
                neighbors = []
                for other in tables:
                    if other.table_id != table.table_id and other.row is not None and other.col is not None:
                        if abs(other.row - table.row) + abs(other.col - table.col) == 1:
                            neighbors.append(other.table_id)
                adjacency[table.table_id] = neighbors
        return adjacency
