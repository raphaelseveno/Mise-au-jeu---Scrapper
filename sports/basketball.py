#!/usr/bin/env python3
"""
Basketball Sport Module - Basketball specific implementation.
"""

from sports.base_sport import BaseSport


class Basketball(BaseSport):
    """Basketball sport implementation."""

    @property
    def sport_key(self) -> str:
        """Return the sport key."""
        return 'basketball'

    # Basketball-specific methods can be added here
    def get_nba_node_id(self) -> str:
        """Get NBA-specific node ID."""
        return self.get_competition_node_id('nba') or self.node_id
