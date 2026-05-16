"""
SonicBolt - Test Suite
测试套件

Comprehensive tests for the SonicBolt TTS engine.
"""

import os
import sys
import tempfile
import unittest

# Add src to path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from sonicbolt.engine import (
    TTSEngine, AudioConfig, TextPreprocessor,
    PhonemeGenerator, AudioSynthesizer,
)
from sonicbolt.batch import BatchProcessor
from sonicbolt.utils import (
    validate_audio_config, format_duration,
    format_file_size, generate_silence, generate_tone,
    estimate_file_size, read_text_file,
)


class TestAudioConfig(unittest.TestCase):
    """Test AudioConfig class."""

    def test_default_config(self):
        config = AudioConfig()
        self.assertEqual(config.sample_rate, 22050)
        self.assertEqual(config.bits_per_sample, 16)
        self.assertEqual(config.channels, 1)
        self.assertEqual(config.speed, 1.0)
        self.assertEqual(config.pitch, 1.0)
        self.assertEqual(config.volume, 1.0)

    def test_custom_config(self):
        config = AudioConfig(sample_rate=44100, speed=1.5, pitch=0.8, volume=0.5)
        self.assertEqual(config.sample_rate, 44100)
        self.assertEqual(config.speed, 1.5)

    def test_speed_clamping(self):
        config = AudioConfig(speed=10.0)
        self.assertEqual(config.speed, 4.0)
        config = AudioConfig(speed=0.01)
        self.assertEqual(config.speed, 0.25)

    def test_pitch_clamping(self):
        config = AudioConfig(pitch=5.0)
        self.assertEqual(config.pitch, 2.0)
        config = AudioConfig(pitch=0.1)
        self.assertEqual(config.pitch, 0.5)

    def test_volume_clamping(self):
        config = AudioConfig(volume=5.0)
        self.assertEqual(config.volume, 2.0)
        config = AudioConfig(volume=-1.0)
        self.assertEqual(config.volume, 0.0)

    def test_byte_rate(self):
        config = AudioConfig(sample_rate=22050, channels=1, bits_per_sample=16)
        self.assertEqual(config.byte_rate, 44100)

    def test_block_align(self):
        config = AudioConfig(channels=1, bits_per_sample=16)
        self.assertEqual(config.block_align, 2)


class TestTextPreprocessor(unittest.TestCase):
    """Test TextPreprocessor class."""

    def test_empty_text(self):
        self.assertEqual(TextPreprocessor.preprocess(""), "")
        self.assertEqual(TextPreprocessor.preprocess("   "), "")

    def test_whitespace_normalization(self):
        result = TextPreprocessor.preprocess("  hello   world  ")
        self.assertEqual(result, "hello world")

    def test_split_sentences_simple(self):
        text = "Hello world. How are you? I am fine!"
        sentences = TextPreprocessor.split_sentences(text)
        self.assertEqual(len(sentences), 3)
        self.assertEqual(sentences[0], "Hello world.")
        self.assertEqual(sentences[1], "How are you?")

    def test_split_sentences_long(self):
        # Text with commas for natural break points
        text = "word, " * 150
        sentences = TextPreprocessor.split_sentences(text, max_length=50)
        self.assertTrue(all(len(s) <= 60 for s in sentences))

    def test_expand_numbers(self):
        result = TextPreprocessor.expand_numbers("I have 3 cats")
        self.assertIn("three", result)

    def test_number_to_words(self):
        self.assertEqual(TextPreprocessor._number_to_words(0), "zero")
        self.assertEqual(TextPreprocessor._number_to_words(5), "five")
        self.assertEqual(TextPreprocessor._number_to_words(42), "forty two")


class TestPhonemeGenerator(unittest.TestCase):
    """Test PhonemeGenerator class."""

    def test_empty_text(self):
        phonemes = PhonemeGenerator.text_to_phonemes("")
        self.assertEqual(phonemes, [])

    def test_simple_text(self):
        phonemes = PhonemeGenerator.text_to_phonemes("hi")
        self.assertTrue(len(phonemes) > 0)
        self.assertTrue(all(p['type'] == 'phoneme' for p in phonemes))

    def test_vowel_detection(self):
        phonemes = PhonemeGenerator.text_to_phonemes("aeiou")
        vowels = [p for p in phonemes if p.get('is_vowel')]
        self.assertEqual(len(vowels), 5)

    def test_pause_generation(self):
        phonemes = PhonemeGenerator.text_to_phonemes("hello world")
        pauses = [p for p in phonemes if p['type'] == 'pause']
        self.assertTrue(len(pauses) > 0)

    def test_frequency_mapping(self):
        phonemes = PhonemeGenerator.text_to_phonemes("a")
        self.assertTrue(phonemes[0]['frequency'] > 0)


class TestAudioSynthesizer(unittest.TestCase):
    """Test AudioSynthesizer class."""

    def setUp(self):
        self.config = AudioConfig()
        self.synthesizer = AudioSynthesizer(self.config)

    def test_silence_generation(self):
        phonemes = [{'type': 'pause', 'duration': 0.1}]
        audio = self.synthesizer.synthesize(phonemes)
        self.assertTrue(len(audio) > 0)
        # Silence should be all zeros
        self.assertEqual(audio, b'\x00' * len(audio))

    def test_phoneme_generation(self):
        phonemes = [{'type': 'phoneme', 'char': 'a', 'is_vowel': True, 'frequency': 220, 'sounds': ['ə']}]
        audio = self.synthesizer.synthesize(phonemes)
        self.assertTrue(len(audio) > 0)
        # 16-bit audio should have even length
        self.assertEqual(len(audio) % 2, 0)

    def test_empty_phonemes(self):
        audio = self.synthesizer.synthesize([])
        self.assertEqual(audio, b'')


class TestTTSEngine(unittest.TestCase):
    """Test TTSEngine class."""

    def setUp(self):
        self.config = AudioConfig()
        self.engine = TTSEngine(self.config)

    def test_empty_text(self):
        audio = self.engine.text_to_audio("")
        self.assertEqual(audio, b'')

    def test_simple_text(self):
        audio = self.engine.text_to_audio("hello")
        self.assertTrue(len(audio) > 0)

    def test_longer_text(self):
        audio_short = self.engine.text_to_audio("hi")
        audio_long = self.engine.text_to_audio("hello world, this is a test")
        self.assertTrue(len(audio_long) > len(audio_short))

    def test_wav_output(self):
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
            output_path = f.name
        try:
            result = self.engine.text_to_wav("hello world", output_path)
            self.assertTrue(os.path.exists(result))
            self.assertTrue(os.path.getsize(result) > 44)  # WAV header is 44 bytes

            # Verify WAV header
            with open(result, 'rb') as f:
                header = f.read(4)
                self.assertEqual(header, b'RIFF')
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)

    def test_wav_header_structure(self):
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
            output_path = f.name
        try:
            self.engine.text_to_wav("test", output_path)
            with open(output_path, 'rb') as f:
                data = f.read()
            # RIFF header
            self.assertEqual(data[0:4], b'RIFF')
            self.assertEqual(data[8:12], b'WAVE')
            # fmt chunk
            self.assertEqual(data[12:16], b'fmt ')
            # data chunk
            self.assertEqual(data[36:40], b'data')
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)

    def test_duration_estimation(self):
        duration = self.engine.get_audio_duration("hello world")
        self.assertTrue(duration > 0)

    def test_speed_affects_output(self):
        engine_fast = TTSEngine(AudioConfig(speed=2.0))
        engine_slow = TTSEngine(AudioConfig(speed=0.5))
        audio_fast = engine_fast.text_to_audio("hello world")
        audio_slow = engine_slow.text_to_audio("hello world")
        # Faster speed should produce shorter audio
        self.assertTrue(len(audio_fast) < len(audio_slow))


class TestBatchProcessor(unittest.TestCase):
    """Test BatchProcessor class."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.config = AudioConfig()
        self.processor = BatchProcessor(self.config, max_workers=2)

        # Create test files
        for i in range(3):
            filepath = os.path.join(self.temp_dir, f"test_{i}.txt")
            with open(filepath, 'w') as f:
                f.write(f"Test file number {i}. Hello world.")

    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_process_files(self):
        input_files = [
            os.path.join(self.temp_dir, f"test_{i}.txt")
            for i in range(3)
        ]
        output_dir = os.path.join(self.temp_dir, "output")
        results = self.processor.process_files(input_files, output_dir)

        self.assertEqual(results['success'], 3)
        self.assertEqual(results['failed'], 0)
        self.assertEqual(len(results['output_files']), 3)

    def test_process_nonexistent_file(self):
        results = self.processor.process_files(
            ["/nonexistent/file.txt"],
            self.temp_dir
        )
        self.assertEqual(results['failed'], 1)

    def test_discover_text_files(self):
        files = self.processor.discover_text_files(self.temp_dir)
        self.assertEqual(len(files), 3)

    def test_discover_recursive(self):
        sub_dir = os.path.join(self.temp_dir, "sub")
        os.makedirs(sub_dir)
        with open(os.path.join(sub_dir, "nested.txt"), 'w') as f:
            f.write("Nested file content")

        files = self.processor.discover_text_files(self.temp_dir, recursive=True)
        self.assertTrue(len(files) >= 4)


class TestUtils(unittest.TestCase):
    """Test utility functions."""

    def test_validate_audio_config_valid(self):
        result = validate_audio_config(22050, 1.0, 1.0, 1.0)
        self.assertTrue(result['valid'])
        self.assertEqual(len(result['errors']), 0)

    def test_validate_audio_config_invalid(self):
        result = validate_audio_config(99999, 10.0, 5.0, 5.0)
        self.assertFalse(result['valid'])
        self.assertTrue(len(result['errors']) > 0)

    def test_format_duration(self):
        self.assertEqual(format_duration(30), "30.0s")
        self.assertIn("m", format_duration(90))

    def test_format_file_size(self):
        self.assertIn("B", format_file_size(100))
        self.assertIn("KB", format_file_size(2048))

    def test_generate_silence(self):
        silence = generate_silence(0.1)
        self.assertEqual(len(silence), 4410)  # 0.1s * 22050 * 2 bytes
        self.assertEqual(silence, b'\x00' * len(silence))

    def test_generate_tone(self):
        tone = generate_tone(440, 0.1)
        self.assertTrue(len(tone) > 0)
        self.assertEqual(len(tone) % 2, 0)

    def test_estimate_file_size(self):
        size = estimate_file_size(100)
        self.assertTrue(size > 44)  # At least WAV header


if __name__ == '__main__':
    unittest.main(verbosity=2)
