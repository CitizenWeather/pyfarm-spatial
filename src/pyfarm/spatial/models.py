"""Models for spatial zone management."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable


@dataclass(frozen=True)
class Coordinate:
    """2D position (x, y) for layout mapping."""

    x: float
    y: float

    def distance_to(self, other: Coordinate) -> float:
        """Euclidean distance to another coordinate."""
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5


@dataclass
class Zone:
    """Physical zone within a farm location."""

    zone_id: str
    location_id: str
    name: str
    area_m2: float
    crop_type: str
    coordinates: Coordinate
    equipment: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.zone_id:
            raise ValueError("zone_id cannot be empty")
        if not self.location_id:
            raise ValueError("location_id cannot be empty")
        if self.area_m2 <= 0:
            raise ValueError("area_m2 must be positive")


@runtime_checkable
class ZoneRegistry(Protocol):
    """Async protocol for zone persistence and spatial queries."""

    async def get_zone(self, zone_id: str) -> Zone | None:
        """Retrieve a single zone by ID."""
        ...

    async def list_zones(self, location_id: str | None = None) -> list[Zone]:
        """List zones, optionally filtered by location."""
        ...

    async def create_zone(self, zone: Zone) -> None:
        """Create a new zone."""
        ...

    async def update_zone(self, zone_id: str, updates: dict[str, Any]) -> None:
        """Update zone fields."""
        ...

    async def delete_zone(self, zone_id: str) -> None:
        """Delete a zone."""
        ...

    async def get_zones_by_crop(self, crop_type: str, location_id: str | None = None) -> list[Zone]:
        """Query zones by crop type."""
        ...

    async def get_zones_by_equipment(self, equipment_name: str) -> list[Zone]:
        """Query zones containing specific equipment."""
        ...
