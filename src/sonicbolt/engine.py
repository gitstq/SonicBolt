"""
SonicBolt - Core TTS Engine
核心文本转语音引擎模块

Provides the main TTS synthesis pipeline including text preprocessing,
phoneme generation, audio synthesis, and post-processing.
"""

import struct
import math
import re
import os
from typing import Optional, List, Tuple


class AudioConfig:
    """Audio output configuration."""

    def __init__(
        self,
        sample_rate: int = 22050,
        bits_per_sample: int = 16,
        channels: int = 1,
        speed: float = 1.0,
        pitch: float = 1.0,
        volume: float = 1.0,
    ):
        self.sample_rate = sample_rate
        self.bits_per_sample = bits_per_sample
        self.channels = channels
        self.speed = max(0.25, min(4.0, speed))
        self.pitch = max(0.5, min(2.0, pitch))
        self.volume = max(0.0, min(2.0, volume))

    @property
    def byte_rate(self) -> int:
        return self.sample_rate * self.channels * (self.bits_per_sample // 8)

    @property
    def block_align(self) -> int:
        return self.channels * (self.bits_per_sample // 8)


class TextPreprocessor:
    """Text preprocessing and segmentation engine."""

    # Common abbreviations that should not be split
    ABBREVIATIONS = {
        "Mr.", "Mrs.", "Ms.", "Dr.", "Prof.", "Sr.", "Jr.",
        "vs.", "etc.", "e.g.", "i.e.", "a.m.", "p.m.",
        "Inc.", "Ltd.", "Co.", "Corp.", "St.",
    }

    # Sentence ending punctuation
    SENTENCE_ENDINGS = re.compile(r'(?<=[.!?。！？\n])\s+')

    # Number patterns
    NUMBER_PATTERN = re.compile(r'\d+')

    # Clean up excessive whitespace
    WHITESPACE_CLEAN = re.compile(r'\s+')

    @classmethod
    def preprocess(cls, text: str) -> str:
        """Clean and normalize input text."""
        if not text:
            return ""
        # Normalize whitespace
        text = cls.WHITESPACE_CLEAN.sub(' ', text.strip())
        # Normalize line endings
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        return text

    @classmethod
    def split_sentences(cls, text: str, max_length: int = 200) -> List[str]:
        """Split text into sentences suitable for TTS processing."""
        text = cls.preprocess(text)
        if not text:
            return []

        # Split by sentence endings
        segments = cls.SENTENCE_ENDINGS.split(text)

        # Further split long segments
        result = []
        for seg in segments:
            seg = seg.strip()
            if not seg:
                continue
            if len(seg) <= max_length:
                result.append(seg)
            else:
                # Split by commas or other natural break points
                sub_segments = re.split(r'(?<=[,，;；:：、])\s*', seg)
                current = ""
                for sub in sub_segments:
                    if len(current) + len(sub) > max_length and current:
                        result.append(current.strip())
                        current = sub
                    else:
                        current += sub
                if current.strip():
                    result.append(current.strip())

        return result if result else [text]

    @classmethod
    def expand_numbers(cls, text: str) -> str:
        """Convert numbers to their spoken form (basic implementation)."""
        def replace_number(match):
            num = int(match.group())
            if num < 0 or num > 999999:
                return match.group()
            return cls._number_to_words(num)

        return cls.NUMBER_PATTERN.sub(replace_number, text)

    @staticmethod
    def _number_to_words(num: int) -> str:
        """Convert a number to English words."""
        if num == 0:
            return "zero"
        units = ["", "one", "two", "three", "four", "five",
                 "six", "seven", "eight", "nine"]
        teens = ["ten", "eleven", "twelve", "thirteen", "fourteen",
                 "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
        tens = ["", "ten", "twenty", "thirty", "forty", "fifty",
                "sixty", "seventy", "eighty", "ninety"]

        result = ""
        if num >= 1000:
            result += units[num // 1000] + " thousand "
            num %= 1000
        if num >= 100:
            result += units[num // 100] + " hundred "
            num %= 100
        if num >= 20:
            result += tens[num // 10] + " "
            num %= 10
        if 10 <= num < 20:
            result += teens[num - 10] + " "
        elif num > 0:
            result += units[num] + " "
        return result.strip()


class PhonemeGenerator:
    """Generate phoneme sequences from text for synthesis."""

    # Basic phoneme mapping for English
    VOWELS = "aeiouAEIOU"
    CONSONANTS = "bcdfghjklmnpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ"

    # Simple letter-to-sound rules (simplified for demo)
    LETTER_SOUNDS = {
        'a': ['ə', 'æ', 'ɑ'], 'e': ['ɛ', 'i', 'ə'], 'i': ['ɪ', 'aɪ'],
        'o': ['ɒ', 'oʊ', 'ɔ'], 'u': ['ʌ', 'u', 'ju'],
        'th': ['θ', 'ð'], 'sh': ['ʃ'], 'ch': ['tʃ'], 'ph': ['f'],
        'ng': ['ŋ'], 'wh': ['w'], 'ck': ['k'], 'ough': ['ɔ'],
    }

    @classmethod
    def text_to_phonemes(cls, text: str) -> List[dict]:
        """Convert text to a sequence of phoneme descriptors."""
        text = text.lower()
        phonemes = []

        i = 0
        while i < len(text):
            char = text[i]

            # Skip non-alphabetic characters (add silence)
            if not char.isalpha():
                if char in ' .,;:!?':
                    phonemes.append({'type': 'pause', 'duration': 0.05})
                i += 1
                continue

            # Check for digraphs
            if i + 1 < len(text):
                digraph = text[i:i+2]
                if digraph in cls.LETTER_SOUNDS:
                    sounds = cls.LETTER_SOUNDS[digraph]
                    phonemes.append({
                        'type': 'phoneme',
                        'char': digraph,
                        'sounds': sounds,
                        'is_vowel': digraph[0] in cls.VOWELS,
                        'frequency': cls._char_to_frequency(digraph[0]),
                    })
                    i += 2
                    continue

            # Single character
            sounds = cls.LETTER_SOUNDS.get(char, ['_'])
            phonemes.append({
                'type': 'phoneme',
                'char': char,
                'sounds': sounds,
                'is_vowel': char in cls.VOWELS,
                'frequency': cls._char_to_frequency(char),
            })
            i += 1

        return phonemes

    @staticmethod
    def _char_to_frequency(char: str) -> float:
        """Map a character to a base frequency for synthesis."""
        # Map characters to frequencies (simplified formant synthesis)
        char_freq_map = {
            'a': 220, 'e': 330, 'i': 400, 'o': 270, 'u': 180,
            'b': 120, 'c': 150, 'd': 160, 'f': 200, 'g': 140,
            'h': 250, 'j': 280, 'k': 190, 'l': 210, 'm': 130,
            'n': 170, 'p': 145, 'q': 155, 'r': 230, 's': 320,
            't': 175, 'v': 195, 'w': 240, 'x': 260, 'y': 290, 'z': 310,
        }
        return char_freq_map.get(char.lower(), 200)


class AudioSynthesizer:
    """Synthesize audio from phoneme sequences."""

    def __init__(self, config: Optional[AudioConfig] = None):
        self.config = config or AudioConfig()

    def synthesize(self, phonemes: List[dict]) -> bytes:
        """Generate raw audio bytes from phoneme sequence."""
        audio_data = bytearray()

        for phoneme in phonemes:
            if phoneme['type'] == 'pause':
                # Generate silence
                silence_samples = int(
                    phoneme['duration'] * self.config.sample_rate / self.config.speed
                )
                silence = b'\x00\x00' * silence_samples
                audio_data.extend(silence)
            elif phoneme['type'] == 'phoneme':
                # Generate tone for phoneme
                samples = self._generate_phoneme_audio(phoneme)
                audio_data.extend(samples)

        return bytes(audio_data)

    def _generate_phoneme_audio(self, phoneme: dict) -> bytes:
        """Generate audio samples for a single phoneme."""
        base_freq = phoneme.get('frequency', 200)
        is_vowel = phoneme.get('is_vowel', False)

        # Vowels are longer and more resonant
        duration = 0.08 if is_vowel else 0.04
        num_samples = int(duration * self.config.sample_rate / self.config.speed)

        # Apply pitch adjustment
        freq = base_freq * self.config.pitch

        samples = bytearray()
        for i in range(num_samples):
            t = i / self.config.sample_rate

            if is_vowel:
                # Vowel: richer harmonic content
                sample = (
                    0.5 * math.sin(2 * math.pi * freq * t) +
                    0.25 * math.sin(2 * math.pi * freq * 2 * t) +
                    0.125 * math.sin(2 * math.pi * freq * 3 * t)
                )
            else:
                # Consonant: noise-like with some pitch
                noise = (hash(str(i) + phoneme['char']) % 1000) / 1000.0 - 0.5
                sample = 0.3 * math.sin(2 * math.pi * freq * t) + 0.4 * noise

            # Apply volume
            sample *= self.config.volume

            # Apply envelope (attack-decay)
            envelope_pos = i / num_samples
            if envelope_pos < 0.1:
                sample *= envelope_pos / 0.1  # Attack
            elif envelope_pos > 0.7:
                sample *= (1.0 - envelope_pos) / 0.3  # Decay

            # Clamp and convert to 16-bit signed integer
            sample = max(-1.0, min(1.0, sample))
            int_sample = int(sample * 32767)
            samples.extend(struct.pack('<h', int_sample))

        return bytes(samples)


class TTSEngine:
    """Main TTS engine orchestrating the full pipeline."""

    def __init__(self, config: Optional[AudioConfig] = None):
        self.config = config or AudioConfig()
        self.preprocessor = TextPreprocessor()
        self.phoneme_gen = PhonemeGenerator()
        self.synthesizer = AudioSynthesizer(self.config)

    def text_to_audio(self, text: str) -> bytes:
        """Convert text to raw audio bytes."""
        if not text or not text.strip():
            return b''

        # Step 1: Preprocess text
        sentences = self.preprocessor.split_sentences(text)

        # Step 2: Generate phonemes and synthesize each sentence
        all_audio = bytearray()
        for sentence in sentences:
            phonemes = self.phoneme_gen.text_to_phonemes(sentence)
            audio = self.synthesizer.synthesize(phonemes)
            all_audio.extend(audio)
            # Add inter-sentence pause
            pause_samples = int(0.15 * self.config.sample_rate / self.config.speed)
            all_audio.extend(b'\x00\x00' * pause_samples)

        return bytes(all_audio)

    def text_to_wav(self, text: str, output_path: str) -> str:
        """Convert text to WAV file."""
        audio_data = self.text_to_audio(text)
        if not audio_data:
            raise ValueError("No audio data generated from input text")

        wav_data = self._create_wav(audio_data)
        os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else '.', exist_ok=True)

        with open(output_path, 'wb') as f:
            f.write(wav_data)

        return output_path

    def _create_wav(self, audio_data: bytes) -> bytes:
        """Wrap raw audio data in WAV format."""
        data_size = len(audio_data)
        config = self.config

        wav = bytearray()

        # RIFF header
        wav.extend(b'RIFF')
        wav.extend(struct.pack('<I', 36 + data_size))  # File size - 8
        wav.extend(b'WAVE')

        # fmt chunk
        wav.extend(b'fmt ')
        wav.extend(struct.pack('<I', 16))  # Chunk size
        wav.extend(struct.pack('<H', 1))   # PCM format
        wav.extend(struct.pack('<H', config.channels))
        wav.extend(struct.pack('<I', config.sample_rate))
        wav.extend(struct.pack('<I', config.byte_rate))
        wav.extend(struct.pack('<H', config.block_align))
        wav.extend(struct.pack('<H', config.bits_per_sample))

        # data chunk
        wav.extend(b'data')
        wav.extend(struct.pack('<I', data_size))
        wav.extend(audio_data)

        return bytes(wav)

    def get_audio_duration(self, text: str) -> float:
        """Estimate audio duration in seconds for given text."""
        sentences = self.preprocessor.split_sentences(text)
        total_phonemes = 0
        for sentence in sentences:
            phonemes = self.phoneme_gen.text_to_phonemes(sentence)
            for p in phonemes:
                if p['type'] == 'phoneme':
                    total_phonemes += 1
                elif p['type'] == 'pause':
                    total_phonemes += 0.5

        # Average phoneme duration adjusted by speed
        avg_duration = 0.06 / self.config.speed
        return total_phonemes * avg_duration
