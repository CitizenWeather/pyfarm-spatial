"""In-memory ZoneRegistry implementation for testing."""
from __future__ import annotations

from typing import Any

from pyfarm.spatial.models import Coordinate, Zone, ZoneRegistry


class MemoryZoneRegistry:
    """In-memory zone storage (testing / default implementation)."""

    def __init__(self) -> None:
        self._zones: dict[str, Zone] = {}

    async def get_zone(self, zone_id: str) -> Zone | None:
        return self._zones.get(zone_id)

    async def list_zones(self, location_id: str | None = None) -> list[Zone]:
        zones = list(self._zones.values())
        if location_id:
            zones = [z for z in zones if z.location_id == location_id]
        return zones

    async def create_zone(self, zone: Zone) -> None:
        if zone.zone_id in self._zones:
            raise ValueError(f"Zone {zone.zone_id} already exists")
        self._zones[zone.zone_id] = zone

    async def update_zone(self, zone_id: str, updates: dict[str, Any]) -> None:
        if zone_id not in self._zones:
            raise ValueError(f"Zone {zone_id} not found")
        zone = self._zones[zone_id]
        for key, value in updates.items():
            if hasattr(zone, key):
                setattr(zone, key, value)

    async def delete_zone(self, zone_id: str) -> None:
        if zone_id in self._zones:
            del self._zones[zone_id]

    async def get_zones_by_crop(self, crop_type: str, location_id: str | None = None) -> list[Zone]:
        zones = [z for z in self._zones.values() if z.crop_type == crop_type]
        if location_id:
            zones = [z for z in zones if z.location_id == location_id]
        return zones

    async def get_zones_by_equipment(self, equipment_name: str) -> list[Zone]:
        return [z for z in self._zones.values() if equipment_name in z.equipment]
