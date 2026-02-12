#!/usr/bin/env python3
"""
Base Sport Class - Abstract base class for sport-specific implementations.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import json
from pathlib import Path


class BaseSport(ABC):
    """Abstract base class for sport-specific implementations."""

    def __init__(self, config_path: str = "config/sports_config.json"):
        """
        Initialize the sport.

        Args:
            config_path: Path to sports configuration file
        """
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.sport_config = self._get_sport_config()
        self.api_config = self.config.get('api', {})

    @property
    @abstractmethod
    def sport_key(self) -> str:
        """Return the sport key used in configuration (e.g., 'hockey', 'soccer')."""
        pass

    @property
    def sport_name(self) -> str:
        """Return the display name of the sport."""
        return self.sport_config.get('display_name', self.sport_key.title())

    @property
    def node_id(self) -> str:
        """Return the sport's node ID."""
        return self.sport_config.get('node_id')

    def _load_config(self) -> Dict[str, Any]:
        """Load sports configuration from JSON file."""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")

        with open(self.config_path, 'r') as f:
            return json.load(f)

    def _get_sport_config(self) -> Dict[str, Any]:
        """Get configuration for this specific sport."""
        sports = self.config.get('sports', {})
        sport_config = sports.get(self.sport_key)

        if not sport_config:
            raise ValueError(f"Sport '{self.sport_key}' not found in configuration")

        if not sport_config.get('enabled', False):
            raise ValueError(f"Sport '{self.sport_key}' is not enabled in configuration")

        return sport_config

    def get_competition_node_id(self, competition_key: str) -> Optional[str]:
        """
        Get node ID for a specific competition.

        Args:
            competition_key: Competition key (e.g., 'nhl', 'mls')

        Returns:
            Node ID or None if not found
        """
        competitions = self.sport_config.get('competitions', {})
        competition = competitions.get(competition_key, {})
        return competition.get('node_id')

    def list_competitions(self) -> Dict[str, str]:
        """
        List all available competitions for this sport.

        Returns:
            Dictionary of competition keys to names
        """
        competitions = self.sport_config.get('competitions', {})
        return {key: comp.get('name', key) for key, comp in competitions.items()}

    def get_scraper_config(self) -> Dict[str, Any]:
        """
        Get complete configuration for initializing a scraper.

        Returns:
            Dictionary with sport_config and api_config
        """
        return {
            'sport_config': self.sport_config,
            'api_config': self.api_config
        }

    def __repr__(self) -> str:
        """String representation."""
        return f"{self.__class__.__name__}(sport='{self.sport_name}', node_id='{self.node_id}')"
