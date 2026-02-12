#!/usr/bin/env python3
"""
Baseball Sport Module - Baseball specific implementation.
"""

from sports.base_sport import BaseSport


class Baseball(BaseSport):
    """Baseball sport implementation."""

    @property
    def sport_key(self) -> str:
        """Return the sport key."""
        return 'baseball'

    # Baseball-specific methods can be added here
    def get_mlb_node_id(self) -> str:
        """Get MLB-specific node ID."""
        return self.get_competition_node_id('mlb') or self.node_id
