"""SpatialBehavior — zone and layout management operations."""
from __future__ import annotations

from typing import Any

from pyfarm.spatial.models import Coordinate, Zone, ZoneRegistry


class SpatialBehavior:
    """Async operations for zone management and spatial queries."""

    def __init__(self, registry: ZoneRegistry) -> None:
        self.registry = registry

    async def get_zone(self, zone_id: str) -> Zone:
        """Retrieve a zone; raise if not found."""
        zone = await self.registry.get_zone(zone_id)
        if not zone:
            raise ValueError(f"Zone {zone_id} not found")
        return zone

    async def list_zones(self, location_id: str | None = None) -> list[Zone]:
        """List all zones, optionally filtered by location."""
        return await self.registry.list_zones(location_id)

    async def create_zone(
        self,
        zone_id: str,
        location_id: str,
        name: str,
        area_m2: float,
        crop_type: str,
        x: float,
        y: float,
        equipment: list[str] | None = None,
    ) -> Zone:
        """Create a new zone with spatial coordinates."""
        zone = Zone(
            zone_id=zone_id,
            location_id=location_id,
            name=name,
            area_m2=area_m2,
            crop_type=crop_type,
            coordinates=Coordinate(x=x, y=y),
            equipment=equipment or [],
        )
        await self.registry.create_zone(zone)
        return zone

    async def add_equipment_to_zone(self, zone_id: str, equipment_name: str) -> None:
        """Register equipment in a zone."""
        zone = await self.get_zone(zone_id)
        if equipment_name not in zone.equipment:
            zone.equipment.append(equipment_name)
            await self.registry.update_zone(zone_id, {"equipment": zone.equipment})

    async def get_zones_for_crop(self, crop_type: str, location_id: str | None = None) -> list[Zone]:
        """Find all zones for a crop type."""
        return await self.registry.get_zones_by_crop(crop_type, location_id)

    async def get_zones_with_equipment(self, equipment_name: str) -> list[Zone]:
        """Find all zones containing specific equipment."""
        return await self.registry.get_zones_by_equipment(equipment_name)

    async def get_adjacent_zones(self, zone_id: str, max_distance: float) -> list[Zone]:
        """Find zones within max_distance meters."""
        zone = await self.get_zone(zone_id)
        all_zones = await self.registry.list_zones()
        adjacent = []
        for other in all_zones:
            if other.zone_id != zone_id:
                dist = zone.coordinates.distance_to(other.coordinates)
                if dist <= max_distance:
                    adjacent.append(other)
        return adjacent

    async def update_zone_metadata(self, zone_id: str, key: str, value: Any) -> None:
        """Update a single metadata key."""
        zone = await self.get_zone(zone_id)
        new_meta = {**zone.metadata, key: value}
        await self.registry.update_zone(zone_id, {"metadata": new_meta})
