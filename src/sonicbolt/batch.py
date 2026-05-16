"""
SonicBolt - Batch Processor
批量处理模块

Handles batch text-to-speech conversion with parallel processing,
file discovery, and progress tracking.
"""

import os
import time
from typing import List, Optional, Callable
from concurrent.futures import ThreadPoolExecutor, as_completed

from .engine import TTSEngine, AudioConfig


class BatchProcessor:
    """Batch TTS processing engine."""

    def __init__(self, config: Optional[AudioConfig] = None, max_workers: int = 4):
        self.config = config or AudioConfig()
        self.max_workers = max_workers
        self.engine = TTSEngine(self.config)

    def process_files(
        self,
        input_files: List[str],
        output_dir: str,
        progress_callback: Optional[Callable[[int, int, str], None]] = None,
    ) -> dict:
        """
        Process multiple text files in batch.

        Args:
            input_files: List of input text file paths
            output_dir: Directory for output WAV files
            progress_callback: Optional callback(completed, total, filepath)

        Returns:
            Dictionary with processing results
        """
        os.makedirs(output_dir, exist_ok=True)

        results = {
            'total': len(input_files),
            'success': 0,
            'failed': 0,
            'skipped': 0,
            'total_time': 0,
            'output_files': [],
            'errors': [],
        }

        start_time = time.time()

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {}
            for filepath in input_files:
                basename = os.path.splitext(os.path.basename(filepath))[0]
                output_path = os.path.join(output_dir, f"{basename}.wav")
                future = executor.submit(self._process_single, filepath, output_path)
                futures[future] = filepath

            completed = 0
            for future in as_completed(futures):
                filepath = futures[future]
                completed += 1

                try:
                    output = future.result()
                    results['success'] += 1
                    results['output_files'].append(output)
                except Exception as e:
                    results['failed'] += 1
                    results['errors'].append({'file': filepath, 'error': str(e)})

                if progress_callback:
                    progress_callback(completed, len(input_files), filepath)

        results['total_time'] = time.time() - start_time
        return results

    def _process_single(self, input_path: str, output_path: str) -> str:
        """Process a single text file."""
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input file not found: {input_path}")

        with open(input_path, 'r', encoding='utf-8') as f:
            text = f.read()

        if not text.strip():
            raise ValueError(f"Empty file: {input_path}")

        return self.engine.text_to_wav(text, output_path)

    def discover_text_files(self, directory: str, recursive: bool = False) -> List[str]:
        """Discover text files in a directory."""
        extensions = {'.txt', '.md', '.text', '.rst', '.log'}
        found = []

        if recursive:
            for root, dirs, files in os.walk(directory):
                for f in files:
                    if os.path.splitext(f)[1].lower() in extensions:
                        found.append(os.path.join(root, f))
        else:
            for f in os.listdir(directory):
                filepath = os.path.join(directory, f)
                if os.path.isfile(filepath) and os.path.splitext(f)[1].lower() in extensions:
                    found.append(filepath)

        return sorted(found)
