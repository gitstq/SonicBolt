"""
SonicBolt - Utility Functions
工具函数模块

Common utility functions used across the SonicBolt codebase.
"""

import os
import struct
import math
from typing import Optional


def validate_audio_config(sample_rate: int, speed: float, pitch: float, volume: float) -> dict:
    """Validate and normalize audio configuration parameters."""
    errors = []

    if sample_rate not in (8000, 11025, 16000, 22050, 44100, 48000):
        errors.append(f"Unsupported sample rate: {sample_rate}. Use 8000/11025/16000/22050/44100/48000")

    if not 0.25 <= speed <= 4.0:
        errors.append(f"Speed must be between 0.25 and 4.0, got {speed}")

    if not 0.5 <= pitch <= 2.0:
        errors.append(f"Pitch must be between 0.5 and 2.0, got {pitch}")

    if not 0.0 <= volume <= 2.0:
        errors.append(f"Volume must be between 0.0 and 2.0, got {volume}")

    return {
        'valid': len(errors) == 0,
        'errors': errors,
        'normalized': {
            'sample_rate': sample_rate,
            'speed': max(0.25, min(4.0, speed)),
            'pitch': max(0.5, min(2.0, pitch)),
            'volume': max(0.0, min(2.0, volume)),
        }
    }


def format_duration(seconds: float) -> str:
    """Format duration in seconds to human-readable string."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    minutes = int(seconds // 60)
    secs = seconds % 60
    return f"{minutes}m {secs:.1f}s"


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def read_text_file(filepath: str, encoding: str = 'utf-8') -> str:
    """Read text from a file with fallback encoding."""
    try:
        with open(filepath, 'r', encoding=encoding) as f:
            return f.read()
    except UnicodeDecodeError:
        with open(filepath, 'r', encoding='latin-1') as f:
            return f.read()


def generate_silence(duration_seconds: float, sample_rate: int = 22050) -> bytes:
    """Generate silence audio bytes."""
    num_samples = int(duration_seconds * sample_rate)
    return b'\x00\x00' * num_samples


def generate_tone(
    frequency: float,
    duration_seconds: float,
    sample_rate: int = 22050,
    volume: float = 0.5,
) -> bytes:
    """Generate a simple sine wave tone."""
    num_samples = int(duration_seconds * sample_rate)
    samples = bytearray()

    for i in range(num_samples):
        t = i / sample_rate
        sample = volume * math.sin(2 * math.pi * frequency * t)

        # Apply envelope
        pos = i / num_samples
        if pos < 0.05:
            sample *= pos / 0.05
        elif pos > 0.95:
            sample *= (1.0 - pos) / 0.05

        int_sample = int(max(-1.0, min(1.0, sample)) * 32767)
        samples.extend(struct.pack('<h', int_sample))

    return bytes(samples)


def estimate_file_size(text_length: int, sample_rate: int = 22050, speed: float = 1.0) -> int:
    """Estimate output WAV file size based on text length."""
    # Rough estimate: ~6 phonemes per word, ~0.06s per phoneme
    avg_phoneme_duration = 0.06 / speed
    estimated_duration = text_length * 0.3 * avg_phoneme_duration  # rough chars to phonemes
    bytes_per_second = sample_rate * 2  # 16-bit mono
    return int(estimated_duration * bytes_per_second) + 44  # +44 for WAV header
