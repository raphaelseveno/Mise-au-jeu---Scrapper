#!/usr/bin/env python3
"""
Soccer Sport Module - Soccer/football specific implementation.
"""

from sports.base_sport import BaseSport


class Soccer(BaseSport):
    """Soccer sport implementation."""

    @property
    def sport_key(self) -> str:
        """Return the sport key."""
        return 'soccer'

    # Soccer-specific methods can be added here
    def get_mls_node_id(self) -> str:
        """Get MLS-specific node ID."""
        return self.get_competition_node_id('mls') or self.node_id
