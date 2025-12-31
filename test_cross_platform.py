#!/usr/bin/env python3
"""
Cross-platform compatibility test script
Verifies that the QR Generator app works on Windows, macOS, and Linux
"""

import sys
import platform
import os
from pathlib import Path

def test_platform_detection():
    """Test platform detection and configuration"""
    print("=" * 60)
    print("CROSS-PLATFORM COMPATIBILITY TEST")
    print("=" * 60)

    # System information
    print("\nSystem Information:")
    print(f"  Platform: {platform.platform()}")
    print(f"  System: {platform.system()}")
    print(f"  Release: {platform.release()}")
    print(f"  Python Version: {sys.version}")
    print(f"  Python Implementation: {platform.python_implementation()}")

    # Platform-specific checks
    print("\nPlatform Detection:")
    if sys.platform == 'win32':
        print("  ✓ Windows detected")
        print(f"  Windows Version: {platform.win32_ver()}")
    elif sys.platform == 'darwin':
        print("  ✓ macOS detected")
        print(f"  macOS Version: {platform.mac_ver()[0]}")
    elif sys.platform.startswith('linux'):
        print("  ✓ Linux detected")
        try:
            with open('/etc/os-release') as f:
                for line in f:
                    if line.startswith('PRETTY_NAME'):
                        print(f"  Distribution: {line.split('=')[1].strip().strip('\"')}")
                        break
        except:
            pass
    else:
        print(f"  ⚠ Unknown platform: {sys.platform}")

    return True

def test_path_handling():
    """Test cross-platform path handling"""
    print("\nPath Handling Test:")

    # Test path separators
    test_path = Path("test") / "path" / "file.txt"
    print(f"  Path with separators: {test_path}")
    print(f"  Resolved separator: '{os.sep}'")

    # Test home directory
    home = Path.home()
    print(f"  Home directory: {home}")

    # Test current directory
    cwd = Path.cwd()
    print(f"  Current directory: {cwd}")

    return True

def test_file_permissions():
    """Test file creation and permissions"""
    print("\nFile System Test:")

    # Test file creation
    test_file = Path("test_file.tmp")
    try:
        test_file.write_text("test content")
        print(f"  ✓ File creation successful")

        # Test file reading
        content = test_file.read_text()
        print(f"  ✓ File reading successful")

        # Clean up
        test_file.unlink()
        print(f"  ✓ File deletion successful")

        return True
    except Exception as e:
        print(f"  ✗ File operation failed: {e}")
        return False

def test_encoding():
    """Test Unicode and encoding support"""
    print("\nEncoding Test:")

    # Test Unicode strings
    test_strings = [
        "English text",
        "中文测试",
        "日本語テスト",
        "한국어 테스트",
        "Русский текст",
        "العربية",
        "😀 Emoji test 🎉"
    ]

    for text in test_strings:
        try:
            # Test encoding/decoding
            encoded = text.encode('utf-8')
            decoded = encoded.decode('utf-8')
            if decoded == text:
                print(f"  ✓ {text[:20]}...")
            else:
                print(f"  ✗ Failed: {text[:20]}...")
                return False
        except Exception as e:
            print(f"  ✗ Encoding error for '{text[:20]}...': {e}")
            return False

    return True

def test_dependencies():
    """Test that all required dependencies can be imported"""
    print("\nDependency Test:")

    dependencies = [
        ('PySide6', 'Qt Framework'),
        ('qrcode', 'QR Code Generation'),
        ('PIL', 'Image Processing'),
    ]

    all_found = True
    for module_name, description in dependencies:
        try:
            __import__(module_name)
            print(f"  ✓ {description} ({module_name})")
        except ImportError as e:
            print(f"  ✗ Missing: {description} ({module_name})")
            all_found = False

    return all_found

def test_executable_compatibility():
    """Test PyInstaller compatibility features"""
    print("\nExecutable Compatibility:")

    # Check if running as frozen executable
    if getattr(sys, 'frozen', False):
        print("  ✓ Running as frozen executable")
        print(f"  Executable path: {sys.executable}")

        # Check bundle directory
        if hasattr(sys, '_MEIPASS'):
            print(f"  Bundle directory: {sys._MEIPASS}")
    else:
        print("  ✓ Running as Python script (not frozen)")
        print(f"  Script path: {__file__}")

    # Check for PyInstaller environment
    try:
        import PyInstaller
        print(f"  ✓ PyInstaller available")
    except ImportError:
        print("  ⚠ PyInstaller not installed (needed for building executables)")

    return True

def main():
    """Run all compatibility tests"""
    print("\nStarting cross-platform compatibility tests...\n")

    tests = [
        ("Platform Detection", test_platform_detection),
        ("Path Handling", test_path_handling),
        ("File Permissions", test_file_permissions),
        ("Encoding Support", test_encoding),
        ("Dependencies", test_dependencies),
        ("Executable Compatibility", test_executable_compatibility),
    ]

    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ {test_name} crashed: {e}")
            results.append((test_name, False))

    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    passed = 0
    failed = 0

    for test_name, result in results:
        if result:
            print(f"  ✓ {test_name}: PASSED")
            passed += 1
        else:
            print(f"  ✗ {test_name}: FAILED")
            failed += 1

    print("\n" + "-" * 60)
    print(f"Total: {passed} passed, {failed} failed")

    if failed == 0:
        print("\n✓ All compatibility tests passed!")
        print("The application should work correctly on this platform.")
    else:
        print(f"\n⚠ {failed} test(s) failed. Some features may not work correctly.")

    return failed == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)