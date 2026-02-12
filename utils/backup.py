#!/usr/bin/env python3
"""
Backup Manager - Automatic timestamped backups for scraped data.
"""

import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional


class BackupManager:
    """Manage automated backups of scraped data."""

    def __init__(self, sport_name: str, base_data_dir: str = "data"):
        """
        Initialize backup manager for a specific sport.

        Args:
            sport_name: Name of the sport (e.g., 'hockey', 'soccer')
            base_data_dir: Base directory for all data storage
        """
        self.sport_name = sport_name
        self.base_dir = Path(base_data_dir)
        self.sport_dir = self.base_dir / sport_name
        self.current_dir = self.sport_dir / "current"
        self.backups_dir = self.sport_dir / "backups"

        # Create directories if they don't exist
        self.current_dir.mkdir(parents=True, exist_ok=True)
        self.backups_dir.mkdir(parents=True, exist_ok=True)

    def create_backup(self, data: Dict[str, Any], filename: Optional[str] = None) -> str:
        """
        Create a timestamped backup of the data.

        Args:
            data: Data to backup
            filename: Optional custom filename (without extension)

        Returns:
            Path to the created backup file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        if filename:
            backup_filename = f"{filename}_{timestamp}.json"
        else:
            backup_filename = f"{self.sport_name}_{timestamp}.json"

        backup_path = self.backups_dir / backup_filename

        with open(backup_path, 'w') as f:
            json.dump(data, f, indent=2)

        return str(backup_path)

    def save_current(self, data: Dict[str, Any], filename: Optional[str] = None) -> str:
        """
        Save data as the current version (overwrites existing).

        Args:
            data: Data to save
            filename: Optional custom filename (defaults to sport_name.json)

        Returns:
            Path to the saved file
        """
        if filename:
            current_filename = f"{filename}.json" if not filename.endswith('.json') else filename
        else:
            current_filename = f"{self.sport_name}.json"

        current_path = self.current_dir / current_filename

        with open(current_path, 'w') as f:
            json.dump(data, f, indent=2)

        return str(current_path)

    def save_with_backup(self, data: Dict[str, Any], filename: Optional[str] = None) -> Dict[str, str]:
        """
        Save data as current AND create a timestamped backup.

        Args:
            data: Data to save
            filename: Optional custom filename

        Returns:
            Dictionary with paths to both current and backup files
        """
        current_path = self.save_current(data, filename)
        backup_path = self.create_backup(data, filename)

        return {
            'current': current_path,
            'backup': backup_path
        }

    def get_current(self, filename: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Load the current version of the data.

        Args:
            filename: Optional custom filename

        Returns:
            Loaded data or None if file doesn't exist
        """
        if filename:
            current_filename = f"{filename}.json" if not filename.endswith('.json') else filename
        else:
            current_filename = f"{self.sport_name}.json"

        current_path = self.current_dir / current_filename

        if not current_path.exists():
            return None

        with open(current_path, 'r') as f:
            return json.load(f)

    def get_latest_backup(self, filename_pattern: Optional[str] = None) -> Optional[Path]:
        """
        Get the most recent backup file.

        Args:
            filename_pattern: Optional pattern to match (e.g., 'hockey')

        Returns:
            Path to latest backup or None
        """
        pattern = filename_pattern or self.sport_name
        backups = sorted(self.backups_dir.glob(f"{pattern}_*.json"), reverse=True)

        return backups[0] if backups else None

    def cleanup_old_backups(self, max_backups: int = 100) -> int:
        """
        Remove oldest backups if count exceeds max_backups.

        Args:
            max_backups: Maximum number of backups to keep

        Returns:
            Number of backups removed
        """
        backups = sorted(self.backups_dir.glob(f"{self.sport_name}_*.json"))

        if len(backups) <= max_backups:
            return 0

        # Remove oldest backups
        backups_to_remove = backups[:len(backups) - max_backups]
        removed_count = 0

        for backup in backups_to_remove:
            try:
                backup.unlink()
                removed_count += 1
            except Exception as e:
                print(f"Failed to remove {backup}: {e}")

        return removed_count

    def list_backups(self, limit: int = 10) -> list:
        """
        List recent backups.

        Args:
            limit: Maximum number of backups to list

        Returns:
            List of backup file paths (newest first)
        """
        backups = sorted(self.backups_dir.glob(f"{self.sport_name}_*.json"), reverse=True)
        return backups[:limit]


# Convenience function
def auto_backup(sport_name: str, data: Dict[str, Any], filename: Optional[str] = None) -> Dict[str, str]:
    """
    Convenience function for quick auto-backup.

    Args:
        sport_name: Sport name
        data: Data to backup
        filename: Optional custom filename

    Returns:
        Paths to saved files
    """
    manager = BackupManager(sport_name)
    return manager.save_with_backup(data, filename)
