"""pyfarm-spatial — zone mapping and equipment layout.

Provides:
  Zone              — spatial zone configuration (location, crop, equipment)
  ZoneRegistry      — @runtime_checkable async protocol for zone persistence
  MemoryZoneRegistry— in-memory implementation (testing)
  SpatialBehavior   — async operations for zone and layout management
  Coordinate        — (x, y) positions for equipment and zone mapping
"""
from __future__ import annotations

from pyfarm.spatial.models import Coordinate, Zone, ZoneRegistry
from pyfarm.spatial.registry import MemoryZoneRegistry
from pyfarm.spatial.behavior import SpatialBehavior

__all__ = ["Coordinate", "Zone", "ZoneRegistry", "MemoryZoneRegistry", "SpatialBehavior"]
__version__ = "0.1.0"
