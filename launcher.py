#!/usr/bin/env python3
"""
QR Code Generator - Universal Launcher
Handles environment setup, building, and packaging
"""

import sys
import os
import subprocess
import argparse
import shutil
import zipfile
from pathlib import Path
from datetime import datetime

# Fix Windows console encoding issues
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Project configuration
PROJECT_ROOT = Path(__file__).parent.absolute()
VENV_NAME = "qr_venv"
APP_NAME = "QRGenerator"
VERSION = "1.0.0"

class Launcher:
    """Main launcher class for QR Generator app"""

    def __init__(self):
        self.project_root = PROJECT_ROOT
        self.venv_path = self.project_root / VENV_NAME
        self.python_exe = self._get_python_exe()
        self.pip_exe = self._get_pip_exe()

    def _get_python_exe(self) -> Path:
        """Get path to Python executable in venv"""
        if sys.platform == 'win32':
            return self.venv_path / 'Scripts' / 'python.exe'
        return self.venv_path / 'bin' / 'python'

    def _get_pip_exe(self) -> Path:
        """Get path to pip executable in venv"""
        if sys.platform == 'win32':
            return self.venv_path / 'Scripts' / 'pip.exe'
        return self.venv_path / 'bin' / 'pip'

    def _run_command(self, cmd: list, capture_output: bool = False) -> subprocess.CompletedProcess:
        """Run a command and handle errors"""
        print(f"Running: {' '.join(str(c) for c in cmd)}")
        try:
            result = subprocess.run(cmd, capture_output=capture_output, text=True, check=True)
            return result
        except subprocess.CalledProcessError as e:
            print(f"Error running command: {e}")
            if capture_output and e.stderr:
                print(f"Error output: {e.stderr}")
            sys.exit(1)

    def init(self, force: bool = False):
        """Initialize virtual environment and install dependencies"""
        print("=" * 60)
        print("INITIALIZING QR GENERATOR ENVIRONMENT")
        print("=" * 60)

        # Check if venv exists
        if self.venv_path.exists() and not force:
            print(f"Virtual environment already exists at {self.venv_path}")
            response = input("Recreate? (y/N): ")
            if response.lower() != 'y':
                print("Using existing environment")
                self.update_dependencies()
                return

        # Create virtual environment
        if self.venv_path.exists():
            print(f"Removing existing venv at {self.venv_path}")
            shutil.rmtree(self.venv_path)

        print(f"Creating virtual environment at {self.venv_path}")
        self._run_command([sys.executable, "-m", "venv", str(self.venv_path)])

        # Upgrade pip
        print("Upgrading pip...")
        self._run_command([str(self.python_exe), "-m", "pip", "install", "--upgrade", "pip"])

        # Install dependencies
        self.update_dependencies()

        print("\n" + "=" * 60)
        print("INITIALIZATION COMPLETE!")
        print(f"Virtual environment created at: {self.venv_path}")
        print("You can now run: python launcher.py run")
        print("=" * 60)

    def update_dependencies(self):
        """Update/install dependencies from requirements.txt"""
        requirements_file = self.project_root / "requirements.txt"
        if not requirements_file.exists():
            print(f"Warning: {requirements_file} not found")
            return

        print(f"Installing dependencies from {requirements_file}")
        self._run_command([str(self.pip_exe), "install", "-r", str(requirements_file)])

    def run(self, debug: bool = False):
        """Run the QR Generator application"""
        if not self.venv_path.exists():
            print("Virtual environment not found. Running init first...")
            self.init()

        print("=" * 60)
        print("LAUNCHING QR GENERATOR")
        print("=" * 60)

        app_file = self.project_root / "qr_app.py"
        if not app_file.exists():
            print(f"Error: {app_file} not found")
            sys.exit(1)

        cmd = [str(self.python_exe), str(app_file)]
        if debug:
            cmd.append("--debug")

        self._run_command(cmd)

    def build(self, onefile: bool = True, clean: bool = False):
        """Build standalone executable using PyInstaller"""
        if not self.venv_path.exists():
            print("Virtual environment not found. Running init first...")
            self.init()

        print("=" * 60)
        print("BUILDING STANDALONE EXECUTABLE")
        print("=" * 60)

        # Clean previous build
        if clean:
            for dir_name in ['build', 'dist']:
                dir_path = self.project_root / dir_name
                if dir_path.exists():
                    print(f"Cleaning {dir_path}")
                    shutil.rmtree(dir_path)

        # Check for spec file
        spec_file = self.project_root / f"{APP_NAME}.spec"
        if not spec_file.exists():
            print(f"Error: {spec_file} not found")
            sys.exit(1)

        # Build with PyInstaller
        print(f"Building from {spec_file}")
        pyinstaller_exe = self.venv_path / ('Scripts' if sys.platform == 'win32' else 'bin') / 'pyinstaller'

        cmd = [str(pyinstaller_exe), str(spec_file)]
        if clean:
            cmd.append("--clean")

        self._run_command(cmd)

        # Report results
        dist_dir = self.project_root / 'dist'
        if dist_dir.exists():
            print("\n" + "=" * 60)
            print("BUILD COMPLETE!")
            print(f"Output directory: {dist_dir}")
            print("Contents:")
            for item in dist_dir.iterdir():
                size = item.stat().st_size if item.is_file() else 0
                size_mb = size / (1024 * 1024)
                print(f"  - {item.name} ({size_mb:.2f} MB)" if size else f"  - {item.name}/")
            print("=" * 60)
        else:
            print("Error: Build failed - dist directory not created")
            sys.exit(1)

    def package(self, output_dir: str = None):
        """Create distributable package (ZIP)"""
        print("=" * 60)
        print("CREATING DISTRIBUTABLE PACKAGE")
        print("=" * 60)

        # Check if executable exists
        dist_dir = self.project_root / 'dist'
        if not dist_dir.exists():
            print("No build found. Running build first...")
            self.build()

        # Determine output directory
        if output_dir:
            output_path = Path(output_dir)
        else:
            output_path = self.project_root / 'packages'

        output_path.mkdir(parents=True, exist_ok=True)

        # Create timestamp for filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Platform-specific packaging
        system = sys.platform
        if system == 'darwin':
            platform_name = 'macOS'
            archive_ext = '.zip'
        elif system == 'win32':
            platform_name = 'Windows'
            archive_ext = '.zip'
        else:
            platform_name = 'Linux'
            archive_ext = '.tar.gz'

        archive_name = f"{APP_NAME}_v{VERSION}_{platform_name}_{timestamp}{archive_ext}"
        archive_path = output_path / archive_name

        # Create archive
        if archive_ext == '.zip':
            print(f"Creating ZIP archive: {archive_path}")
            with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                # Add executable(s)
                for item in dist_dir.iterdir():
                    if item.is_file():
                        zf.write(item, item.name)
                    elif item.is_dir():
                        for root, dirs, files in os.walk(item):
                            for file in files:
                                file_path = Path(root) / file
                                arc_name = file_path.relative_to(dist_dir)
                                zf.write(file_path, arc_name)

                # Add README
                readme_file = self.project_root / 'README.md'
                if readme_file.exists():
                    zf.write(readme_file, 'README.md')
        else:
            # For Linux, use tar.gz
            import tarfile
            print(f"Creating tar.gz archive: {archive_path}")
            with tarfile.open(archive_path, 'w:gz') as tf:
                for item in dist_dir.iterdir():
                    tf.add(item, arcname=item.name)

                readme_file = self.project_root / 'README.md'
                if readme_file.exists():
                    tf.add(readme_file, arcname='README.md')

        print("\n" + "=" * 60)
        print("PACKAGE CREATED!")
        print(f"Location: {archive_path}")
        print(f"Size: {archive_path.stat().st_size / (1024*1024):.2f} MB")
        print("=" * 60)

    def test(self):
        """Run tests"""
        print("=" * 60)
        print("RUNNING TESTS")
        print("=" * 60)

        # Test QR engine
        print("Testing QR engine...")
        test_file = self.project_root / "qr_engine.py"
        if test_file.exists():
            self._run_command([str(self.python_exe), str(test_file)])
        else:
            print(f"Warning: {test_file} not found")

        print("\nTests complete!")

    def zip_source(self, output_dir: str = None):
        """Create source code backup"""
        print("=" * 60)
        print("CREATING SOURCE BACKUP")
        print("=" * 60)

        # Determine output directory
        if output_dir:
            output_path = Path(output_dir)
        else:
            output_path = self.project_root

        output_path.mkdir(parents=True, exist_ok=True)

        # Create timestamp for filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_name = f"QR-App-source-{timestamp}.zip"
        archive_path = output_path / archive_name

        # Files to include
        include_patterns = [
            '*.py',
            '*.spec',
            '*.txt',
            '*.md',
            '*.json',
            '*.ini'
        ]

        # Directories to exclude
        exclude_dirs = {
            '__pycache__',
            VENV_NAME,
            'build',
            'dist',
            'packages',
            '.git',
            '.pytest_cache',
            'node_modules'
        }

        print(f"Creating source archive: {archive_path}")
        with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for pattern in include_patterns:
                for file_path in self.project_root.glob(pattern):
                    if file_path.is_file():
                        # Check if file is in excluded directory
                        if not any(exc in file_path.parts for exc in exclude_dirs):
                            arc_name = file_path.relative_to(self.project_root)
                            zf.write(file_path, arc_name)
                            print(f"  Added: {arc_name}")

        print("\n" + "=" * 60)
        print("SOURCE BACKUP CREATED!")
        print(f"Location: {archive_path}")
        print(f"Size: {archive_path.stat().st_size / 1024:.2f} KB")
        print("=" * 60)

    def clean(self):
        """Clean build artifacts"""
        print("=" * 60)
        print("CLEANING BUILD ARTIFACTS")
        print("=" * 60)

        dirs_to_clean = ['build', 'dist', '__pycache__']
        for dir_name in dirs_to_clean:
            dir_path = self.project_root / dir_name
            if dir_path.exists():
                print(f"Removing {dir_path}")
                shutil.rmtree(dir_path)

        # Clean .pyc files
        for pyc_file in self.project_root.glob('**/*.pyc'):
            print(f"Removing {pyc_file}")
            pyc_file.unlink()

        print("\nClean complete!")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="QR Code Generator - Universal Launcher",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python launcher.py init          # Initialize environment
  python launcher.py run           # Run the application
  python launcher.py build         # Build executable
  python launcher.py package        # Create distributable package
  python launcher.py test          # Run tests
  python launcher.py zip           # Create source backup
  python launcher.py clean         # Clean build artifacts

For more information, see README.md
        """
    )

    parser.add_argument('command',
        choices=['init', 'run', 'build', 'package', 'test', 'zip', 'clean'],
        help='Command to execute')

    parser.add_argument('--force', action='store_true',
        help='Force operation (e.g., recreate venv)')

    parser.add_argument('--debug', action='store_true',
        help='Run in debug mode')

    parser.add_argument('--output-dir',
        help='Output directory for package/zip commands')

    parser.add_argument('--clean-build', action='store_true',
        help='Clean before building')

    args = parser.parse_args()

    launcher = Launcher()

    if args.command == 'init':
        launcher.init(force=args.force)
    elif args.command == 'run':
        launcher.run(debug=args.debug)
    elif args.command == 'build':
        launcher.build(clean=args.clean_build)
    elif args.command == 'package':
        launcher.package(output_dir=args.output_dir)
    elif args.command == 'test':
        launcher.test()
    elif args.command == 'zip':
        launcher.zip_source(output_dir=args.output_dir)
    elif args.command == 'clean':
        launcher.clean()


if __name__ == "__main__":
    main()