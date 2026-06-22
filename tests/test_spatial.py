"""Smoke tests for pyfarm-spatial."""
from __future__ import annotations

import pytest

from pyfarm.spatial import (
    Coordinate,
    MemoryZoneRegistry,
    SpatialBehavior,
    Zone,
    ZoneRegistry,
)


# ---------------------------------------------------------------------------
# Coordinate
# ---------------------------------------------------------------------------

def test_coordinate_creation():
    c = Coordinate(x=10.0, y=20.0)
    assert c.x == 10.0
    assert c.y == 20.0


def test_coordinate_distance():
    c1 = Coordinate(x=0.0, y=0.0)
    c2 = Coordinate(x=3.0, y=4.0)
    assert c1.distance_to(c2) == 5.0


# ---------------------------------------------------------------------------
# Zone models
# ---------------------------------------------------------------------------

def test_zone_valid():
    zone = Zone(
        zone_id="z1",
        location_id="loc1",
        name="Zone A",
        area_m2=100.0,
        crop_type="lettuce",
        coordinates=Coordinate(0.0, 0.0),
    )
    assert zone.name == "Zone A"


def test_zone_invalid_area():
    with pytest.raises(ValueError, match="area_m2 must be positive"):
        Zone(
            zone_id="z1",
            location_id="loc1",
            name="Bad",
            area_m2=-10.0,
            crop_type="lettuce",
            coordinates=Coordinate(0.0, 0.0),
        )


def test_zone_empty_zone_id():
    with pytest.raises(ValueError, match="zone_id cannot be empty"):
        Zone(
            zone_id="",
            location_id="loc1",
            name="Bad",
            area_m2=100.0,
            crop_type="lettuce",
            coordinates=Coordinate(0.0, 0.0),
        )


# ---------------------------------------------------------------------------
# Protocol conformance
# ---------------------------------------------------------------------------

async def test_memory_registry_is_zone_registry():
    reg = MemoryZoneRegistry()
    assert isinstance(reg, ZoneRegistry)


# ---------------------------------------------------------------------------
# MemoryZoneRegistry
# ---------------------------------------------------------------------------

async def test_memory_registry_create_and_get():
    reg = MemoryZoneRegistry()
    zone = Zone(
        zone_id="z1",
        location_id="loc1",
        name="Test Zone",
        area_m2=50.0,
        crop_type="mushroom",
        coordinates=Coordinate(1.0, 2.0),
    )
    await reg.create_zone(zone)
    retrieved = await reg.get_zone("z1")
    assert retrieved is not None
    assert retrieved.name == "Test Zone"


async def test_memory_registry_list_zones():
    reg = MemoryZoneRegistry()
    zone1 = Zone(
        zone_id="z1",
        location_id="loc1",
        name="Zone 1",
        area_m2=100.0,
        crop_type="lettuce",
        coordinates=Coordinate(0.0, 0.0),
    )
    zone2 = Zone(
        zone_id="z2",
        location_id="loc2",
        name="Zone 2",
        area_m2=200.0,
        crop_type="tomato",
        coordinates=Coordinate(1.0, 1.0),
    )
    await reg.create_zone(zone1)
    await reg.create_zone(zone2)
    zones = await reg.list_zones()
    assert len(zones) == 2


async def test_memory_registry_list_zones_by_location():
    reg = MemoryZoneRegistry()
    z1 = Zone(
        zone_id="z1", location_id="loc1", name="Z1", area_m2=100.0,
        crop_type="lettuce", coordinates=Coordinate(0.0, 0.0),
    )
    z2 = Zone(
        zone_id="z2", location_id="loc2", name="Z2", area_m2=200.0,
        crop_type="lettuce", coordinates=Coordinate(1.0, 1.0),
    )
    await reg.create_zone(z1)
    await reg.create_zone(z2)
    locs1 = await reg.list_zones("loc1")
    assert len(locs1) == 1
    assert locs1[0].zone_id == "z1"


async def test_memory_registry_delete_zone():
    reg = MemoryZoneRegistry()
    zone = Zone(
        zone_id="z1",
        location_id="loc1",
        name="Temp",
        area_m2=50.0,
        crop_type="lettuce",
        coordinates=Coordinate(0.0, 0.0),
    )
    await reg.create_zone(zone)
    await reg.delete_zone("z1")
    retrieved = await reg.get_zone("z1")
    assert retrieved is None


async def test_memory_registry_get_zones_by_crop():
    reg = MemoryZoneRegistry()
    z1 = Zone(
        zone_id="z1", location_id="loc1", name="Z1", area_m2=100.0,
        crop_type="lettuce", coordinates=Coordinate(0.0, 0.0),
    )
    z2 = Zone(
        zone_id="z2", location_id="loc1", name="Z2", area_m2=200.0,
        crop_type="tomato", coordinates=Coordinate(1.0, 1.0),
    )
    await reg.create_zone(z1)
    await reg.create_zone(z2)
    lettuce_zones = await reg.get_zones_by_crop("lettuce")
    assert len(lettuce_zones) == 1
    assert lettuce_zones[0].zone_id == "z1"


async def test_memory_registry_get_zones_by_equipment():
    reg = MemoryZoneRegistry()
    z1 = Zone(
        zone_id="z1",
        location_id="loc1",
        name="Z1",
        area_m2=100.0,
        crop_type="lettuce",
        coordinates=Coordinate(0.0, 0.0),
        equipment=["heater", "humidifier"],
    )
    await reg.create_zone(z1)
    heater_zones = await reg.get_zones_by_equipment("heater")
    assert len(heater_zones) == 1


# ---------------------------------------------------------------------------
# SpatialBehavior
# ---------------------------------------------------------------------------

async def test_behavior_get_zone():
    reg = MemoryZoneRegistry()
    behavior = SpatialBehavior(reg)
    zone = Zone(
        zone_id="z1",
        location_id="loc1",
        name="Test",
        area_m2=100.0,
        crop_type="lettuce",
        coordinates=Coordinate(0.0, 0.0),
    )
    await reg.create_zone(zone)
    retrieved = await behavior.get_zone("z1")
    assert retrieved.name == "Test"


async def test_behavior_create_zone():
    reg = MemoryZoneRegistry()
    behavior = SpatialBehavior(reg)
    zone = await behavior.create_zone(
        zone_id="z1",
        location_id="loc1",
        name="New Zone",
        area_m2=150.0,
        crop_type="basil",
        x=5.0,
        y=10.0,
        equipment=["light"],
    )
    assert zone.name == "New Zone"
    retrieved = await reg.get_zone("z1")
    assert retrieved is not None


async def test_behavior_add_equipment():
    reg = MemoryZoneRegistry()
    behavior = SpatialBehavior(reg)
    zone = Zone(
        zone_id="z1",
        location_id="loc1",
        name="Test",
        area_m2=100.0,
        crop_type="lettuce",
        coordinates=Coordinate(0.0, 0.0),
    )
    await reg.create_zone(zone)
    await behavior.add_equipment_to_zone("z1", "fan")
    z = await reg.get_zone("z1")
    assert "fan" in z.equipment


async def test_behavior_get_adjacent_zones():
    reg = MemoryZoneRegistry()
    behavior = SpatialBehavior(reg)
    z1 = Zone(
        zone_id="z1", location_id="loc1", name="Z1", area_m2=100.0,
        crop_type="lettuce", coordinates=Coordinate(0.0, 0.0),
    )
    z2 = Zone(
        zone_id="z2", location_id="loc1", name="Z2", area_m2=200.0,
        crop_type="lettuce", coordinates=Coordinate(2.0, 0.0),
    )
    z3 = Zone(
        zone_id="z3", location_id="loc1", name="Z3", area_m2=300.0,
        crop_type="lettuce", coordinates=Coordinate(100.0, 100.0),
    )
    await reg.create_zone(z1)
    await reg.create_zone(z2)
    await reg.create_zone(z3)
    adjacent = await behavior.get_adjacent_zones("z1", max_distance=5.0)
    assert len(adjacent) == 1
    assert adjacent[0].zone_id == "z2"
