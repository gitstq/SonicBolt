"""
SonicBolt - CLI Interface
命令行交互界面模块

Provides the main CLI entry point with rich terminal output,
progress display, and user-friendly command interface.
"""

import argparse
import os
import sys
import time
import json
from typing import Optional, List

from .engine import TTSEngine, AudioConfig
from . import __version__


class ProgressBar:
    """Lightweight progress bar for terminal output."""

    def __init__(self, total: int = 100, width: int = 40, prefix: str = ""):
        self.total = total
        self.width = width
        self.prefix = prefix
        self.current = 0

    def update(self, current: int):
        """Update progress bar display."""
        self.current = min(current, self.total)
        ratio = self.current / self.total if self.total > 0 else 0
        filled = int(self.width * ratio)
        bar = '█' * filled + '░' * (self.width - filled)
        percent = ratio * 100
        sys.stdout.write(f'\r{self.prefix} |{bar}| {percent:.1f}%')
        sys.stdout.flush()

    def finish(self):
        """Complete the progress bar."""
        self.update(self.total)
        sys.stdout.write('\n')
        sys.stdout.flush()


class SonicBoltCLI:
    """Main CLI application for SonicBolt TTS Engine."""

    BANNER = r"""
╔══════════════════════════════════════════════════════╗
║                                                      ║
║   ⚡ SonicBolt v{version}                              ║
║   Lightning-Fast Local TTS Engine                    ║
║   极速本地文本转语音引擎                              ║
║                                                      ║
╚══════════════════════════════════════════════════════╝
""".format(version=__version__)

    def __init__(self):
        self.engine: Optional[TTSEngine] = None

    def _create_config(self, args) -> AudioConfig:
        """Create AudioConfig from CLI arguments."""
        return AudioConfig(
            sample_rate=args.sample_rate,
            speed=args.speed,
            pitch=args.pitch,
            volume=args.volume,
        )

    def _print_banner(self):
        """Print the application banner."""
        print(self.BANNER)

    def _print_info(self, message: str):
        """Print an info message."""
        print(f"  ℹ️  {message}")

    def _print_success(self, message: str):
        """Print a success message."""
        print(f"  ✅ {message}")

    def _print_error(self, message: str):
        """Print an error message."""
        print(f"  ❌ {message}", file=sys.stderr)

    def _print_warning(self, message: str):
        """Print a warning message."""
        print(f"  ⚠️  {message}")

    def cmd_speak(self, args):
        """Handle the 'speak' command - synthesize text to audio file."""
        self._print_banner()

        # Get input text
        text = args.text
        if args.file:
            try:
                with open(args.file, 'r', encoding='utf-8') as f:
                    text = f.read()
                self._print_info(f"Read text from file: {args.file}")
            except FileNotFoundError:
                self._print_error(f"File not found: {args.file}")
                return 1
            except Exception as e:
                self._print_error(f"Failed to read file: {e}")
                return 1

        if not text or not text.strip():
            self._print_error("No text input provided. Use -t/--text or -f/--file.")
            return 1

        # Create engine and config
        config = self._create_config(args)
        self.engine = TTSEngine(config)

        # Estimate duration
        duration = self.engine.get_audio_duration(text)
        char_count = len(text.strip())
        self._print_info(f"Input: {char_count} characters")
        self._print_info(f"Estimated duration: {duration:.1f}s")
        self._print_info(f"Config: speed={config.speed}x, pitch={config.pitch}x, volume={config.volume}x")
        print()

        # Synthesize with progress
        self._print_info("Synthesizing audio...")
        start_time = time.time()

        try:
            output_path = self.engine.text_to_wav(text, args.output)
        except Exception as e:
            self._print_error(f"Synthesis failed: {e}")
            return 1

        elapsed = time.time() - start_time
        file_size = os.path.getsize(output_path)

        print()
        self._print_success(f"Audio saved to: {output_path}")
        self._print_info(f"File size: {self._format_size(file_size)}")
        self._print_info(f"Processing time: {elapsed:.2f}s")
        self._print_info(f"Real-time ratio: {duration/max(elapsed, 0.001):.1f}x")

        return 0

    def cmd_batch(self, args):
        """Handle the 'batch' command - batch process multiple text files."""
        self._print_banner()

        if not args.files:
            self._print_error("No input files specified.")
            return 1

        config = self._create_config(args)
        self.engine = TTSEngine(config)

        output_dir = args.output_dir or "."
        os.makedirs(output_dir, exist_ok=True)

        self._print_info(f"Processing {len(args.files)} file(s)...")
        print()

        progress = ProgressBar(total=len(args.files), prefix="  Progress")
        success_count = 0
        failed_files = []

        for i, filepath in enumerate(args.files):
            basename = os.path.splitext(os.path.basename(filepath))[0]
            output_path = os.path.join(output_dir, f"{basename}.wav")

            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    text = f.read()
                self.engine.text_to_wav(text, output_path)
                success_count += 1
            except Exception as e:
                failed_files.append((filepath, str(e)))

            progress.update(i + 1)

        progress.finish()
        print()

        self._print_success(f"Completed: {success_count}/{len(args.files)} files")
        if failed_files:
            self._print_warning(f"Failed: {len(failed_files)} files")
            for fp, err in failed_files:
                self._print_warning(f"  - {fp}: {err}")

        return 0 if not failed_files else 1

    def cmd_info(self, args):
        """Handle the 'info' command - show system and engine info."""
        self._print_banner()

        import platform

        info = {
            "version": __version__,
            "python": platform.python_version(),
            "platform": platform.system(),
            "architecture": platform.machine(),
            "default_sample_rate": 22050,
            "supported_formats": ["wav"],
            "features": [
                "text_to_speech",
                "batch_processing",
                "speed_control",
                "pitch_control",
                "volume_control",
                "multi_language_text",
                "text_preprocessing",
                "sentence_segmentation",
            ],
        }

        print("  📋 System Information")
        print(f"     Python Version:  {info['python']}")
        print(f"     Platform:        {info['platform']} ({info['architecture']})")
        print(f"     Sample Rate:     {info['default_sample_rate']} Hz")
        print(f"     Output Formats:  {', '.join(info['supported_formats'])}")
        print()
        print("  🚀 Supported Features:")
        for feature in info['features']:
            print(f"     ✅ {feature.replace('_', ' ').title()}")

        if args.json:
            print()
            print(json.dumps(info, indent=2))

        return 0

    def cmd_demo(self, args):
        """Handle the 'demo' command - run a demo synthesis."""
        self._print_banner()
        self._print_info("Running demo synthesis...")
        print()

        demos = {
            "en": "Hello! Welcome to SonicBolt, the lightning fast text to speech engine.",
            "zh": "你好！欢迎使用SonicBolt极速文本转语音引擎。",
            "ja": "こんにちは！SonicBoltへようこそ。",
            "mixed": "Hello! This is SonicBolt. 这是一个极速TTS引擎。 こんにちは！",
        }

        config = self._create_config(args)
        self.engine = TTSEngine(config)

        for lang, text in demos.items():
            self._print_info(f"[{lang.upper()}] {text[:50]}...")
            start = time.time()
            try:
                output = self.engine.text_to_wav(text, os.path.join(args.output_dir or ".", f"demo_{lang}.wav"))
                elapsed = time.time() - start
                size = os.path.getsize(output)
                self._print_success(f"  -> {output} ({self._format_size(size)}, {elapsed:.2f}s)")
            except Exception as e:
                self._print_error(f"  -> Failed: {e}")
            print()

        self._print_success("Demo complete!")
        return 0

    @staticmethod
    def _format_size(size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} TB"

    def build_parser(self) -> argparse.ArgumentParser:
        """Build the argument parser."""
        parser = argparse.ArgumentParser(
            prog="sonicbolt",
            description="⚡ SonicBolt - Lightning-Fast Cross-Platform Local TTS Engine CLI",
            epilog="Examples:\n"
                   "  sonicbolt speak -t \"Hello World\" -o output.wav\n"
                   "  sonicbolt speak -f input.txt -o speech.wav --speed 1.5\n"
                   "  sonicbolt batch -f file1.txt file2.txt -o ./output/\n"
                   "  sonicbolt demo\n"
                   "  sonicbolt info",
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )

        parser.add_argument('-v', '--version', action='version', version=f'SonicBolt v{__version__}')

        # Global audio options
        parser.add_argument('--sample-rate', type=int, default=22050,
                           help='Audio sample rate in Hz (default: 22050)')
        parser.add_argument('--speed', type=float, default=1.0,
                           help='Speech speed multiplier 0.25-4.0 (default: 1.0)')
        parser.add_argument('--pitch', type=float, default=1.0,
                           help='Pitch multiplier 0.5-2.0 (default: 1.0)')
        parser.add_argument('--volume', type=float, default=1.0,
                           help='Volume multiplier 0.0-2.0 (default: 1.0)')

        subparsers = parser.add_subparsers(dest='command', help='Available commands')

        # speak command
        speak_parser = subparsers.add_parser('speak', help='Synthesize text to audio file',
                                            aliases=['s'])
        speak_parser.add_argument('-t', '--text', type=str, default='',
                                 help='Input text to synthesize')
        speak_parser.add_argument('-f', '--file', type=str, default=None,
                                 help='Read text from file')
        speak_parser.add_argument('-o', '--output', type=str, default='output.wav',
                                 help='Output WAV file path (default: output.wav)')

        # batch command
        batch_parser = subparsers.add_parser('batch', help='Batch process multiple text files',
                                            aliases=['b'])
        batch_parser.add_argument('-f', '--files', type=str, nargs='+',
                                 help='Input text files')
        batch_parser.add_argument('-o', '--output-dir', type=str, default='./output',
                                 help='Output directory (default: ./output)')

        # info command
        info_parser = subparsers.add_parser('info', help='Show system information',
                                           aliases=['i'])
        info_parser.add_argument('--json', action='store_true',
                                help='Output in JSON format')

        # demo command
        demo_parser = subparsers.add_parser('demo', help='Run demo synthesis',
                                           aliases=['d'])
        demo_parser.add_argument('-o', '--output-dir', type=str, default='.',
                                help='Output directory for demo files')

        return parser

    def run(self, args: Optional[List[str]] = None) -> int:
        """Run the CLI application."""
        parser = self.build_parser()
        parsed = parser.parse_args(args)

        if not parsed.command:
            parser.print_help()
            return 0

        command_map = {
            'speak': self.cmd_speak,
            's': self.cmd_speak,
            'batch': self.cmd_batch,
            'b': self.cmd_batch,
            'info': self.cmd_info,
            'i': self.cmd_info,
            'demo': self.cmd_demo,
            'd': self.cmd_demo,
        }

        handler = command_map.get(parsed.command)
        if handler:
            return handler(parsed)
        else:
            parser.print_help()
            return 1


def main():
    """CLI entry point."""
    cli = SonicBoltCLI()
    sys.exit(cli.run())


if __name__ == '__main__':
    main()
