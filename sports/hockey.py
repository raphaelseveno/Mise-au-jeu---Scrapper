#!/usr/bin/env python3
"""
Hockey Sport Module - Ice hockey specific implementation.
"""

from sports.base_sport import BaseSport


class Hockey(BaseSport):
    """Hockey sport implementation."""

    @property
    def sport_key(self) -> str:
        """Return the sport key."""
        return 'hockey'

    # Hockey-specific methods can be added here
    def get_nhl_node_id(self) -> str:
        """Get NHL-specific node ID."""
        return self.get_competition_node_id('nhl') or self.node_id
