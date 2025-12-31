# QR Code Generator

A cross-platform desktop application for generating QR codes with support for URLs, Wi-Fi configurations, and vCards.

## Features

- **URL/App Links**: Generate QR codes for websites, app URI schemes, and custom protocols
- **Wi-Fi Configuration**: Create QR codes that allow automatic Wi-Fi connection (iOS/Android compatible)
- **vCard Contacts**: Generate contact information QR codes that can be imported directly into phones
- **Customizable Settings**: Adjust error correction level, box size, and border width
- **Export Options**: Save QR codes as PNG or JPEG files
- **Cross-Platform**: Works on Windows, macOS, and Linux

## Installation

### From Source

1. Clone or download this repository
2. Install Python 3.8 or later
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the application:
   ```bash
   python qr_app.py
   ```

### Using the Launcher

The launcher provides convenient commands for building, testing, and packaging:

```bash
# Initialize environment and install dependencies
python launcher.py init

# Run the application
python launcher.py run

# Build standalone executable
python launcher.py build

# Create distributable package
python launcher.py package

# Run tests
python launcher.py test
```

## Building Executables

### Single Executable (Recommended)

```bash
python launcher.py build
```

This creates a single executable file in the `dist/` directory that can be distributed without requiring Python installation.

### Manual Build with PyInstaller

```bash
pyinstaller QRGenerator.spec
```

### Platform-Specific Notes

#### macOS
- The build creates a `.app` bundle that can be dragged to Applications
- Supports both Intel and Apple Silicon Macs
- May require code signing for distribution

#### Windows
- Creates a single `.exe` file
- No console window (GUI only)
- UPX compression enabled for smaller file size

#### Linux
- Creates a single executable file
- May require additional Qt libraries on target system
- Test on target distribution before deployment

## QR Code Types

### URL/App Links
- Standard HTTP/HTTPS URLs
- Custom URI schemes (e.g., `myapp://action`)
- Tel links (`tel:+1234567890`)
- Email links (`mailto:user@example.com`)
- SMS links (`sms:+1234567890`)

### Wi-Fi Configuration
Generates QR codes in the format:
```
WIFI:T:<WPA|WEP|nopass>;S:<SSID>;P:<PASSWORD>;H:<true|false>;;
```
Compatible with:
- iOS Camera app (iOS 11+)
- Android Camera/QR scanner
- Most QR code reader apps

### vCard Contact Information
Generates vCard 3.0 format containing:
- Name (first, last)
- Organization and job title
- Phone number
- Email address
- Website
- Physical address
- Notes

## Error Correction Levels

- **Low (L)**: ~7% error correction
- **Medium (M)**: ~15% error correction (default)
- **Quartile (Q)**: ~25% error correction
- **High (H)**: ~30% error correction

Higher error correction allows QR codes to be read even when partially damaged or obscured.

## Project Structure

```
QR-App/
├── qr_app.py           # Main Qt application
├── qr_engine.py        # QR generation engine
├── launcher.py         # Build and deployment automation
├── QRGenerator.spec    # PyInstaller configuration
├── requirements.txt    # Python dependencies
├── README.md          # This file
└── dist/              # Built executables (created after build)
```

## Requirements

- Python 3.8+
- PySide6 (Qt for Python)
- qrcode with PIL support
- Pillow (PIL fork)
- PyInstaller (for building executables)

## Testing

Run the test suite:
```bash
python launcher.py test
```

Test the QR engine directly:
```bash
python qr_engine.py
```

## Troubleshooting

### ImportError for PySide6
- Solution: Install with `pip install PySide6`
- On some Linux systems: `sudo apt-get install python3-pyside6`

### QR code not scanning
- Increase error correction level
- Increase box size for better resolution
- Ensure adequate contrast between QR code and background

### Build issues on macOS
- Ensure Xcode Command Line Tools are installed
- May need to allow app in Security & Privacy settings

### Build issues on Windows
- Install Visual C++ Redistributable
- Run as Administrator if permission errors occur

## License

This project is provided as-is for educational and commercial use.

## Contributing

Contributions are welcome! Please ensure:
- Code follows PEP 8 style guidelines
- All tests pass
- Cross-platform compatibility is maintained

## Support

For issues or questions, please create an issue in the project repository.