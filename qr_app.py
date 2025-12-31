#!/usr/bin/env python3
"""
QR Code Generator Application
Cross-platform Qt application for generating QR codes
"""

import sys
import os
from pathlib import Path
from typing import Optional
from io import BytesIO

# Qt imports with fallback
try:
    from PySide6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QTabWidget, QLabel, QPushButton, QLineEdit, QComboBox,
        QCheckBox, QGroupBox, QGridLayout, QFileDialog, QMessageBox,
        QSlider, QSpinBox, QTextEdit
    )
    from PySide6.QtCore import Qt, QByteArray, QBuffer, QIODevice
    from PySide6.QtGui import QPixmap, QImage, QIcon
except ImportError:
    print("PySide6 not found. Installing...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "PySide6"])
    from PySide6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QTabWidget, QLabel, QPushButton, QLineEdit, QComboBox,
        QCheckBox, QGroupBox, QGridLayout, QFileDialog, QMessageBox,
        QSlider, QSpinBox, QTextEdit
    )
    from PySide6.QtCore import Qt, QByteArray, QBuffer, QIODevice
    from PySide6.QtGui import QPixmap, QImage, QIcon

from qr_engine import QREngine


class QRGeneratorApp(QMainWindow):
    """Main application window"""

    def __init__(self):
        super().__init__()
        self.qr_engine = QREngine()
        self.current_qr_image = None
        self.init_ui()

    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("QR Code Generator")
        self.setMinimumSize(800, 600)

        # Create central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # Left side: Input tabs
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)

        # Tab widget for different QR types
        self.tab_widget = QTabWidget()
        self.tab_widget.addTab(self.create_url_tab(), "URL / App Link")
        self.tab_widget.addTab(self.create_wifi_tab(), "Wi-Fi")
        self.tab_widget.addTab(self.create_vcard_tab(), "vCard")

        left_layout.addWidget(self.tab_widget)

        # QR settings group
        settings_group = self.create_settings_group()
        left_layout.addWidget(settings_group)

        # Generate button
        self.generate_btn = QPushButton("Generate QR Code")
        self.generate_btn.clicked.connect(self.generate_qr)
        self.generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-size: 16px;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        left_layout.addWidget(self.generate_btn)

        # Right side: Preview and export
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)

        # QR preview
        preview_group = QGroupBox("QR Code Preview")
        preview_layout = QVBoxLayout(preview_group)

        self.qr_label = QLabel("QR Code will appear here")
        self.qr_label.setAlignment(Qt.AlignCenter)
        self.qr_label.setMinimumSize(400, 400)
        self.qr_label.setMaximumSize(400, 400)
        self.qr_label.setStyleSheet("""
            QLabel {
                background-color: #f0f0f0;
                border: 2px dashed #ccc;
                border-radius: 5px;
            }
        """)
        preview_layout.addWidget(self.qr_label)

        # Export buttons
        export_layout = QHBoxLayout()
        self.save_png_btn = QPushButton("Save as PNG")
        self.save_png_btn.clicked.connect(lambda: self.save_qr("PNG"))
        self.save_png_btn.setEnabled(False)

        self.save_jpg_btn = QPushButton("Save as JPEG")
        self.save_jpg_btn.clicked.connect(lambda: self.save_qr("JPEG"))
        self.save_jpg_btn.setEnabled(False)

        export_layout.addWidget(self.save_png_btn)
        export_layout.addWidget(self.save_jpg_btn)
        preview_layout.addLayout(export_layout)

        right_layout.addWidget(preview_group)
        right_layout.addStretch()

        # Add to main layout
        main_layout.addWidget(left_widget, 1)
        main_layout.addWidget(right_widget, 1)

    def create_url_tab(self) -> QWidget:
        """Create URL/App Link input tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # URL input
        layout.addWidget(QLabel("Enter URL or App URI Scheme:"))
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://example.com or myapp://route")
        layout.addWidget(self.url_input)

        # Examples
        examples = QLabel(
            "Examples:\n"
            "  • https://www.google.com\n"
            "  • com.example.app://open\n"
            "  • tel:+1234567890\n"
            "  • mailto:user@example.com\n"
            "  • sms:+1234567890"
        )
        examples.setStyleSheet("color: #666; font-size: 12px;")
        layout.addWidget(examples)

        layout.addStretch()
        return tab

    def create_wifi_tab(self) -> QWidget:
        """Create Wi-Fi configuration input tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # SSID
        layout.addWidget(QLabel("Network Name (SSID):"))
        self.ssid_input = QLineEdit()
        self.ssid_input.setPlaceholderText("MyNetwork")
        layout.addWidget(self.ssid_input)

        # Security type
        layout.addWidget(QLabel("Security Type:"))
        self.security_combo = QComboBox()
        self.security_combo.addItems(["WPA/WPA2", "WEP", "None"])
        self.security_combo.currentTextChanged.connect(self.on_security_changed)
        layout.addWidget(self.security_combo)

        # Password
        layout.addWidget(QLabel("Password:"))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Enter network password")
        layout.addWidget(self.password_input)

        # Show password checkbox
        self.show_password_cb = QCheckBox("Show password")
        self.show_password_cb.toggled.connect(
            lambda checked: self.password_input.setEchoMode(
                QLineEdit.Normal if checked else QLineEdit.Password
            )
        )
        layout.addWidget(self.show_password_cb)

        # Hidden network
        self.hidden_cb = QCheckBox("Hidden SSID")
        layout.addWidget(self.hidden_cb)

        layout.addStretch()
        return tab

    def create_vcard_tab(self) -> QWidget:
        """Create vCard contact input tab"""
        tab = QWidget()
        layout = QGridLayout(tab)

        row = 0

        # Name fields
        layout.addWidget(QLabel("First Name:"), row, 0)
        self.first_name_input = QLineEdit()
        layout.addWidget(self.first_name_input, row, 1)

        row += 1
        layout.addWidget(QLabel("Last Name:"), row, 0)
        self.last_name_input = QLineEdit()
        layout.addWidget(self.last_name_input, row, 1)

        # Organization fields
        row += 1
        layout.addWidget(QLabel("Organization:"), row, 0)
        self.org_input = QLineEdit()
        layout.addWidget(self.org_input, row, 1)

        row += 1
        layout.addWidget(QLabel("Job Title:"), row, 0)
        self.title_input = QLineEdit()
        layout.addWidget(self.title_input, row, 1)

        # Contact fields
        row += 1
        layout.addWidget(QLabel("Phone:"), row, 0)
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("+1-555-123-4567")
        layout.addWidget(self.phone_input, row, 1)

        row += 1
        layout.addWidget(QLabel("Email:"), row, 0)
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("user@example.com")
        layout.addWidget(self.email_input, row, 1)

        row += 1
        layout.addWidget(QLabel("Website:"), row, 0)
        self.website_input = QLineEdit()
        self.website_input.setPlaceholderText("www.example.com")
        layout.addWidget(self.website_input, row, 1)

        # Address
        row += 1
        layout.addWidget(QLabel("Address:"), row, 0)
        self.address_input = QTextEdit()
        self.address_input.setMaximumHeight(60)
        layout.addWidget(self.address_input, row, 1)

        # Note
        row += 1
        layout.addWidget(QLabel("Note:"), row, 0)
        self.note_input = QTextEdit()
        self.note_input.setMaximumHeight(60)
        layout.addWidget(self.note_input, row, 1)

        # Add stretch to push everything to top
        row += 1
        layout.setRowStretch(row, 1)

        return tab

    def create_settings_group(self) -> QGroupBox:
        """Create QR code settings group"""
        group = QGroupBox("QR Code Settings")
        layout = QGridLayout(group)

        # Error correction level
        layout.addWidget(QLabel("Error Correction:"), 0, 0)
        self.error_correction_combo = QComboBox()
        self.error_correction_combo.addItems(["Low (7%)", "Medium (15%)", "Quartile (25%)", "High (30%)"])
        self.error_correction_combo.setCurrentIndex(1)  # Default to Medium
        layout.addWidget(self.error_correction_combo, 0, 1)

        # Box size
        layout.addWidget(QLabel("Box Size:"), 1, 0)
        self.box_size_spin = QSpinBox()
        self.box_size_spin.setRange(1, 20)
        self.box_size_spin.setValue(10)
        layout.addWidget(self.box_size_spin, 1, 1)

        # Border
        layout.addWidget(QLabel("Border:"), 2, 0)
        self.border_spin = QSpinBox()
        self.border_spin.setRange(0, 10)
        self.border_spin.setValue(4)
        layout.addWidget(self.border_spin, 2, 1)

        return group

    def on_security_changed(self, text: str):
        """Handle security type change"""
        if text == "None":
            self.password_input.setEnabled(False)
            self.password_input.clear()
            self.show_password_cb.setEnabled(False)
        else:
            self.password_input.setEnabled(True)
            self.show_password_cb.setEnabled(True)

    def generate_qr(self):
        """Generate QR code based on current tab"""
        current_tab = self.tab_widget.currentIndex()

        # Get QR settings
        ec_map = {'Low (7%)': 'L', 'Medium (15%)': 'M', 'Quartile (25%)': 'Q', 'High (30%)': 'H'}
        error_correction = ec_map[self.error_correction_combo.currentText()]
        box_size = self.box_size_spin.value()
        border = self.border_spin.value()

        try:
            if current_tab == 0:  # URL tab
                url = self.url_input.text().strip()
                if not url:
                    QMessageBox.warning(self, "Warning", "Please enter a URL or URI scheme")
                    return
                self.current_qr_image = self.qr_engine.generate_url_qr(
                    url,
                    error_correction=error_correction,
                    box_size=box_size,
                    border=border
                )

            elif current_tab == 1:  # Wi-Fi tab
                ssid = self.ssid_input.text().strip()
                if not ssid:
                    QMessageBox.warning(self, "Warning", "Please enter a network name (SSID)")
                    return

                security = self.security_combo.currentText()
                password = self.password_input.text()
                hidden = self.hidden_cb.isChecked()

                # Check password requirement
                if security != "None" and not password:
                    QMessageBox.warning(self, "Warning", "Please enter a password for secured networks")
                    return

                self.current_qr_image = self.qr_engine.generate_wifi_qr(
                    ssid=ssid,
                    password=password,
                    security=security,
                    hidden=hidden,
                    error_correction=error_correction,
                    box_size=box_size,
                    border=border
                )

            elif current_tab == 2:  # vCard tab
                # Collect all vCard data
                vcard_data = {
                    'first_name': self.first_name_input.text().strip(),
                    'last_name': self.last_name_input.text().strip(),
                    'organization': self.org_input.text().strip(),
                    'title': self.title_input.text().strip(),
                    'phone': self.phone_input.text().strip(),
                    'email': self.email_input.text().strip(),
                    'website': self.website_input.text().strip(),
                    'address': self.address_input.toPlainText().strip(),
                    'note': self.note_input.toPlainText().strip(),
                }

                # Check if at least one field is filled
                if not any(vcard_data.values()):
                    QMessageBox.warning(self, "Warning", "Please fill at least one contact field")
                    return

                self.current_qr_image = self.qr_engine.generate_vcard_qr(
                    **vcard_data,
                    error_correction=error_correction,
                    box_size=box_size,
                    border=border
                )

            # Display the QR code
            self.display_qr()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate QR code: {str(e)}")

    def display_qr(self):
        """Display generated QR code in preview"""
        if not self.current_qr_image:
            return

        # Convert PIL Image to QPixmap
        buffer = BytesIO()
        self.current_qr_image.save(buffer, format='PNG')
        buffer.seek(0)

        pixmap = QPixmap()
        pixmap.loadFromData(buffer.read())

        # Scale to fit label while maintaining aspect ratio
        scaled_pixmap = pixmap.scaled(
            self.qr_label.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )

        self.qr_label.setPixmap(scaled_pixmap)

        # Enable save buttons
        self.save_png_btn.setEnabled(True)
        self.save_jpg_btn.setEnabled(True)

    def save_qr(self, format: str):
        """Save QR code to file"""
        if not self.current_qr_image:
            return

        # Get save path
        default_name = f"qr_code.{format.lower()}"
        filter_str = f"{format} Files (*.{format.lower()})"

        filepath, _ = QFileDialog.getSaveFileName(
            self,
            "Save QR Code",
            default_name,
            filter_str
        )

        if filepath:
            success = self.qr_engine.save_qr(self.current_qr_image, filepath, format)
            if success:
                QMessageBox.information(self, "Success", f"QR code saved to {filepath}")
            else:
                QMessageBox.critical(self, "Error", "Failed to save QR code")


def main():
    """Main entry point"""
    app = QApplication(sys.argv)

    # Set application metadata
    app.setApplicationName("QR Code Generator")
    app.setOrganizationName("QR App")

    # Set modern style
    app.setStyle('Fusion')

    # Create and show main window
    window = QRGeneratorApp()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()