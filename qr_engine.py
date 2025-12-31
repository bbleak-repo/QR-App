#!/usr/bin/env python3
"""
QR Code Engine Component
Handles QR code generation with configurable parameters
"""

import io
import sys
from typing import Optional, Union
from PIL import Image

try:
    import qrcode
    from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H
except ImportError:
    print("qrcode library not found. Installing...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "qrcode[pil]"])
    import qrcode
    from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H


class QREngine:
    """QR Code generation engine with error correction and size options"""

    ERROR_CORRECTION_LEVELS = {
        'L': ERROR_CORRECT_L,  # ~7% correction
        'M': ERROR_CORRECT_M,  # ~15% correction (default)
        'Q': ERROR_CORRECT_Q,  # ~25% correction
        'H': ERROR_CORRECT_H   # ~30% correction
    }

    def __init__(self):
        self.last_generated = None

    def generate_qr(
        self,
        data: str,
        error_correction: str = 'M',
        box_size: int = 10,
        border: int = 4,
        fill_color: str = 'black',
        back_color: str = 'white'
    ) -> Image.Image:
        """
        Generate QR code from data string

        Args:
            data: Data to encode in QR code
            error_correction: Error correction level ('L', 'M', 'Q', 'H')
            box_size: Size of each box in pixels
            border: Border size in boxes
            fill_color: QR code color
            back_color: Background color

        Returns:
            PIL Image object with QR code
        """
        if not data:
            raise ValueError("Data cannot be empty")

        # Get error correction level
        ec_level = self.ERROR_CORRECTION_LEVELS.get(
            error_correction.upper(),
            ERROR_CORRECT_M
        )

        # Create QR code instance
        qr = qrcode.QRCode(
            version=None,  # Auto-determine version
            error_correction=ec_level,
            box_size=box_size,
            border=border,
        )

        # Add data and optimize
        qr.add_data(data)
        qr.make(fit=True)

        # Create image
        img = qr.make_image(fill_color=fill_color, back_color=back_color)

        # Convert to PIL Image if needed
        if not isinstance(img, Image.Image):
            img = img.get_image()

        self.last_generated = img
        return img

    def save_qr(
        self,
        image: Image.Image,
        filepath: str,
        format: Optional[str] = None
    ) -> bool:
        """
        Save QR code image to file

        Args:
            image: PIL Image to save
            filepath: Output file path
            format: Image format (PNG, JPG, etc.) - auto-detected if None

        Returns:
            True if successful
        """
        try:
            if format:
                image.save(filepath, format=format.upper())
            else:
                image.save(filepath)
            return True
        except Exception as e:
            print(f"Error saving image: {e}")
            return False

    def generate_wifi_qr(
        self,
        ssid: str,
        password: str = "",
        security: str = "WPA",
        hidden: bool = False,
        **kwargs
    ) -> Image.Image:
        """
        Generate Wi-Fi configuration QR code

        Args:
            ssid: Network name
            password: Network password
            security: Security type (WPA, WEP, nopass)
            hidden: Whether network is hidden
            **kwargs: Additional QR generation parameters

        Returns:
            PIL Image with Wi-Fi QR code
        """
        # Map security types
        security_map = {
            'WPA': 'WPA',
            'WPA2': 'WPA',
            'WPA/WPA2': 'WPA',
            'WEP': 'WEP',
            'None': 'nopass',
            'Open': 'nopass'
        }

        auth_type = security_map.get(security, 'WPA')

        # Build Wi-Fi payload string
        # Format: WIFI:T:<WPA|WEP|nopass>;S:<SSID>;P:<PASSWORD>;H:<true|false>;;
        wifi_string = f"WIFI:T:{auth_type};S:{ssid};"

        if auth_type != 'nopass' and password:
            # Escape special characters in password
            escaped_pwd = password.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace(':', '\\:')
            wifi_string += f"P:{escaped_pwd};"

        if hidden:
            wifi_string += "H:true;"

        wifi_string += ";"

        return self.generate_qr(wifi_string, **kwargs)

    def generate_vcard_qr(
        self,
        first_name: str = "",
        last_name: str = "",
        organization: str = "",
        title: str = "",
        phone: str = "",
        email: str = "",
        website: str = "",
        address: str = "",
        note: str = "",
        **kwargs
    ) -> Image.Image:
        """
        Generate vCard contact QR code

        Args:
            Various contact fields
            **kwargs: Additional QR generation parameters

        Returns:
            PIL Image with vCard QR code
        """
        # Build vCard 3.0 format
        vcard_lines = [
            "BEGIN:VCARD",
            "VERSION:3.0"
        ]

        # Add name fields
        if last_name or first_name:
            vcard_lines.append(f"N:{last_name};{first_name};;;")
            full_name = f"{first_name} {last_name}".strip()
            if full_name:
                vcard_lines.append(f"FN:{full_name}")

        # Add organization and title
        if organization:
            vcard_lines.append(f"ORG:{organization}")
        if title:
            vcard_lines.append(f"TITLE:{title}")

        # Add contact info
        if phone:
            # Clean phone number
            clean_phone = ''.join(c for c in phone if c.isdigit() or c == '+')
            vcard_lines.append(f"TEL;TYPE=CELL:{clean_phone}")

        if email:
            vcard_lines.append(f"EMAIL:{email}")

        if website:
            # Ensure URL has protocol
            if not website.startswith(('http://', 'https://')):
                website = f"https://{website}"
            vcard_lines.append(f"URL:{website}")

        if address:
            vcard_lines.append(f"ADR;TYPE=WORK:;;{address};;;;")

        if note:
            vcard_lines.append(f"NOTE:{note}")

        vcard_lines.append("END:VCARD")

        # Join with proper line endings
        vcard_string = "\r\n".join(vcard_lines)

        return self.generate_qr(vcard_string, **kwargs)

    def generate_url_qr(self, url: str, **kwargs) -> Image.Image:
        """
        Generate URL/URI scheme QR code

        Args:
            url: URL or custom URI scheme
            **kwargs: Additional QR generation parameters

        Returns:
            PIL Image with URL QR code
        """
        # Basic validation
        if not url:
            raise ValueError("URL cannot be empty")

        # For standard URLs, ensure protocol
        if '://' not in url:
            # Check if it looks like a web URL
            if url.startswith('www.') or '.' in url:
                url = f"https://{url}"

        return self.generate_qr(url, **kwargs)


def test_engine():
    """Test QR engine functionality"""
    engine = QREngine()

    print("Testing QR Engine...")

    # Test URL QR
    print("1. Generating URL QR...")
    url_qr = engine.generate_url_qr("https://example.com")
    engine.save_qr(url_qr, "test_url.png")
    print("   Saved: test_url.png")

    # Test Wi-Fi QR
    print("2. Generating Wi-Fi QR...")
    wifi_qr = engine.generate_wifi_qr(
        ssid="TestNetwork",
        password="SecurePassword123",
        security="WPA2"
    )
    engine.save_qr(wifi_qr, "test_wifi.png")
    print("   Saved: test_wifi.png")

    # Test vCard QR
    print("3. Generating vCard QR...")
    vcard_qr = engine.generate_vcard_qr(
        first_name="John",
        last_name="Doe",
        organization="ACME Corp",
        title="Engineer",
        phone="+1-555-1234",
        email="john.doe@example.com"
    )
    engine.save_qr(vcard_qr, "test_vcard.png")
    print("   Saved: test_vcard.png")

    print("\nAll tests completed successfully!")


if __name__ == "__main__":
    test_engine()