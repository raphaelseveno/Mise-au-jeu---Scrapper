"""
Utility functions for the Espacejeux odds scraper.
Provides helpers for file I/O, logging, error handling, and data validation.
"""

import json
import os
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List
import gzip
import shutil


class ScraperUtils:
    """Collection of utility functions for the scraper."""

    @staticmethod
    def setup_logging(config: Dict[str, Any]) -> logging.Logger:
        """
        Set up logging configuration.

        Args:
            config: Configuration dictionary containing logging settings

        Returns:
            Configured logger instance
        """
        log_config = config.get('logging', {})
        log_dir = log_config.get('log_directory', 'logs')
        log_file = log_config.get('log_file', 'scraper.log')
        log_level = log_config.get('log_level', 'INFO')

        # Create log directory if it doesn't exist
        Path(log_dir).mkdir(parents=True, exist_ok=True)

        # Configure logger
        logger = logging.getLogger('espacejeux_scraper')
        logger.setLevel(getattr(logging, log_level.upper()))

        # Remove existing handlers
        logger.handlers.clear()

        # File handler
        file_handler = logging.FileHandler(
            os.path.join(log_dir, log_file),
            encoding='utf-8'
        )
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

        # Console handler
        console_handler = logging.StreamHandler()
        console_formatter = logging.Formatter(
            '%(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)

        return logger

    @staticmethod
    def load_config(config_path: str = 'config.json') -> Dict[str, Any]:
        """
        Load configuration from JSON file.

        Args:
            config_path: Path to the configuration file

        Returns:
            Configuration dictionary

        Raises:
            FileNotFoundError: If config file doesn't exist
            json.JSONDecodeError: If config file is invalid JSON
        """
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)

        return config

    @staticmethod
    def save_json(data: Dict[str, Any], file_path: str, compress: bool = False) -> bool:
        """
        Save data to JSON file with optional compression.

        Args:
            data: Data to save
            file_path: Path where to save the file
            compress: Whether to gzip compress the file

        Returns:
            True if successful, False otherwise
        """
        try:
            # Ensure directory exists
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)

            if compress:
                with gzip.open(file_path + '.gz', 'wt', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
            else:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)

            return True
        except Exception as e:
            logging.error(f"Failed to save JSON to {file_path}: {e}")
            return False

    @staticmethod
    def load_json(file_path: str) -> Optional[Dict[str, Any]]:
        """
        Load data from JSON file (supports compressed files).

        Args:
            file_path: Path to the JSON file

        Returns:
            Loaded data or None if failed
        """
        try:
            if file_path.endswith('.gz'):
                with gzip.open(file_path, 'rt', encoding='utf-8') as f:
                    return json.load(f)
            else:
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logging.error(f"Failed to load JSON from {file_path}: {e}")
            return None

    @staticmethod
    def generate_filename(config: Dict[str, Any], data_type: str) -> str:
        """
        Generate timestamped filename based on config.

        Args:
            config: Configuration dictionary
            data_type: Type of data ('live' or 'prematch')

        Returns:
            Generated filename
        """
        storage_config = config.get('data_storage', {})
        timestamp_format = storage_config.get('timestamp_format', '%Y%m%d_%H%M%S')
        file_naming = storage_config.get('file_naming', '{timestamp}_{type}.json')

        timestamp = datetime.now().strftime(timestamp_format)
        filename = file_naming.format(timestamp=timestamp, type=data_type)

        return filename

    @staticmethod
    def get_output_path(config: Dict[str, Any], data_type: str) -> str:
        """
        Get full output path for saving data.

        Args:
            config: Configuration dictionary
            data_type: Type of data ('live' or 'prematch')

        Returns:
            Full file path
        """
        storage_config = config.get('data_storage', {})
        output_dir = storage_config.get('output_directory', 'data')

        if data_type == 'live':
            subdir = storage_config.get('live_subdirectory', 'live')
        elif data_type == 'prematch':
            subdir = storage_config.get('prematch_subdirectory', 'prematch')
        else:
            subdir = 'other'

        filename = ScraperUtils.generate_filename(config, data_type)
        full_path = os.path.join(output_dir, subdir, filename)

        return full_path

    @staticmethod
    def cleanup_old_files(directory: str, max_files: int) -> int:
        """
        Remove oldest files if directory exceeds max file count.

        Args:
            directory: Directory to clean up
            max_files: Maximum number of files to keep

        Returns:
            Number of files removed
        """
        if not os.path.exists(directory):
            return 0

        files = []
        for f in os.listdir(directory):
            file_path = os.path.join(directory, f)
            if os.path.isfile(file_path):
                files.append((file_path, os.path.getmtime(file_path)))

        if len(files) <= max_files:
            return 0

        # Sort by modification time (oldest first)
        files.sort(key=lambda x: x[1])

        # Remove oldest files
        files_to_remove = files[:len(files) - max_files]
        removed_count = 0

        for file_path, _ in files_to_remove:
            try:
                os.remove(file_path)
                removed_count += 1
            except Exception as e:
                logging.error(f"Failed to remove {file_path}: {e}")

        return removed_count

    @staticmethod
    def validate_odds_data(data: Dict[str, Any]) -> bool:
        """
        Validate that the scraped data has expected structure.

        Args:
            data: Data to validate

        Returns:
            True if valid, False otherwise
        """
        if not isinstance(data, dict):
            return False

        # Check for basic metadata
        required_fields = ['timestamp', 'data_type']
        for field in required_fields:
            if field not in data:
                logging.warning(f"Missing required field: {field}")
                return False

        return True

    @staticmethod
    def create_metadata(data_type: str, event_count: int = 0,
                       scraper_version: str = "1.0.0") -> Dict[str, Any]:
        """
        Create metadata object for scraped data.

        Args:
            data_type: Type of data being scraped
            event_count: Number of events scraped
            scraper_version: Version of the scraper

        Returns:
            Metadata dictionary
        """
        return {
            'timestamp': datetime.now().isoformat(),
            'data_type': data_type,
            'event_count': event_count,
            'scraper_version': scraper_version,
            'source': 'Espacejeux'
        }

    @staticmethod
    def filter_data_by_config(data: List[Dict[str, Any]],
                             config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Filter scraped data based on configuration filters.

        Args:
            data: List of events/odds to filter
            config: Configuration dictionary

        Returns:
            Filtered data list
        """
        filters = config.get('filters', {})

        if not filters:
            return data

        filtered_data = data

        # Filter by sports
        sports_filter = filters.get('sports', [])
        if sports_filter:
            filtered_data = [
                item for item in filtered_data
                if item.get('sport', '').lower() in [s.lower() for s in sports_filter]
            ]

        # Filter by leagues
        leagues_filter = filters.get('leagues', [])
        if leagues_filter:
            filtered_data = [
                item for item in filtered_data
                if item.get('league', '').lower() in [l.lower() for l in leagues_filter]
            ]

        # Filter by min/max odds
        min_odds = filters.get('min_odds')
        max_odds = filters.get('max_odds')

        if min_odds is not None or max_odds is not None:
            def check_odds(item):
                odds = item.get('odds', {})
                if not odds:
                    return True

                # Check all odds values
                for odd_value in odds.values():
                    if isinstance(odd_value, (int, float)):
                        if min_odds and odd_value < min_odds:
                            return False
                        if max_odds and odd_value > max_odds:
                            return False

                return True

            filtered_data = [item for item in filtered_data if check_odds(item)]

        return filtered_data

    @staticmethod
    def format_error_message(error: Exception, context: str = "") -> str:
        """
        Format error message for logging.

        Args:
            error: Exception object
            context: Additional context information

        Returns:
            Formatted error message
        """
        error_type = type(error).__name__
        error_msg = str(error)

        if context:
            return f"[{context}] {error_type}: {error_msg}"
        else:
            return f"{error_type}: {error_msg}"

    @staticmethod
    def setup_directories(config: Dict[str, Any]) -> None:
        """
        Create all necessary directories for the scraper.

        Args:
            config: Configuration dictionary
        """
        # Data directories
        storage_config = config.get('data_storage', {})
        output_dir = storage_config.get('output_directory', 'data')
        live_subdir = storage_config.get('live_subdirectory', 'live')
        prematch_subdir = storage_config.get('prematch_subdirectory', 'prematch')

        Path(os.path.join(output_dir, live_subdir)).mkdir(parents=True, exist_ok=True)
        Path(os.path.join(output_dir, prematch_subdir)).mkdir(parents=True, exist_ok=True)

        # Log directory
        log_config = config.get('logging', {})
        log_dir = log_config.get('log_directory', 'logs')
        Path(log_dir).mkdir(parents=True, exist_ok=True)
