import sys
import json
import numpy as np
import resampy
import torch
import gc
from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, QTextEdit, QComboBox, QPushButton
from PyQt6.QtCore import Qt, pyqtSlot

from audio_capture import AudioRecorder, SAMPLE_RATE
from translator import Translator
from utils import get_supported_languages
from whisper_languages import WHISPER_LANGUAGES

class TransparentTranslator(QMainWindow):
    def __init__(self):
        super().__init__()

        self.oldPos = None
        # Window settings
        self.setWindowTitle("Real-time Audio Translator")
        self.setGeometry(100, 100, 800, 300)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setStyleSheet("background-color: rgba(30, 30, 30, 180);")

        # Central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Top bar for controls
        top_bar_layout = QHBoxLayout()

        # Model size dropdown
        self.model_size_combo = QComboBox()
        self.model_size_combo.setStyleSheet(self._get_combo_style())
        self.model_size_combo.addItems(["tiny", "base", "small", "medium", "large"])
        top_bar_layout.addWidget(self.model_size_combo)

        # Source Language dropdown
        self.source_language_combo = QComboBox()
        self.source_language_combo.setStyleSheet(self._get_combo_style())
        self.source_language_combo.addItems(WHISPER_LANGUAGES.keys())
        top_bar_layout.addWidget(self.source_language_combo)

        # Target Language dropdown
        self.target_language_combo = QComboBox()
        self.target_language_combo.setStyleSheet(self._get_combo_style())
        top_bar_layout.addWidget(self.target_language_combo)

        # Apply button
        self.apply_button = QPushButton("Apply")
        self.apply_button.setStyleSheet("background-color: #5cb85c; color: white; padding: 5px 10px; border-radius: 5px;")
        self.apply_button.clicked.connect(self._on_apply_clicked)
        top_bar_layout.addWidget(self.apply_button)

        # Close button
        self.close_button = QPushButton("X")
        self.close_button.setFixedSize(30, 30)
        self.close_button.setStyleSheet("background-color: #d9534f; color: white; border-radius: 15px; font-weight: bold;")
        self.close_button.clicked.connect(self.close)
        
        top_bar_layout.addStretch(1)
        top_bar_layout.addWidget(self.close_button)

        layout.addLayout(top_bar_layout)

        # Text area for translation
        self.translation_output = QTextEdit()
        self.translation_output.setReadOnly(True)
        self.translation_output.setStyleSheet("""
            QTextEdit { font-size: 16px; color: white; background-color: transparent; border: none; }
        """)
        self.translation_output.setPlaceholderText("Starting...")
        layout.addWidget(self.translation_output)

        # Audio and translation setup
        self.recorder = AudioRecorder()
        self.translator = None

        # Connect signals for the UI controls
        # Only source language changes should trigger an immediate UI update
        self.source_language_combo.currentTextChanged.connect(self._on_source_language_change)
        
        # Load settings, which will create the initial translator
        self.load_settings()

        # Audio recorder can be started immediately
        self.recorder.data_ready.connect(self._on_data_ready)
        self.recorder.start()

    def _get_combo_style(self):
        return """
            QComboBox { font-size: 14px; padding: 5px; color: white; background-color: #333; border: 1px solid #555; }
            QComboBox::drop-down { border: none; }
        """

    def _on_apply_clicked(self):
        self._recreate_translator()

    def _recreate_translator(self):
        # Stop and release the old translator first
        if hasattr(self, 'translator') and self.translator:
            # Disconnect signals first to break potential reference cycles
            self.translator.translation_ready.disconnect()
            self.translator.model_loading_started.disconnect()
            self.translator.model_loading_finished.disconnect()

            if self.translator.thread and self.translator.thread.isRunning():
                self.translator.stop()
            
            # Explicitly delete, garbage collect, and clear CUDA cache
            del self.translator
            self.translator = None
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()

        # Get settings from UI
        model_size = self.model_size_combo.currentText()
        source_lang_name = self.source_language_combo.currentText()
        target_lang_name = self.target_language_combo.currentText()
        
        source_lang_code = WHISPER_LANGUAGES.get(source_lang_name)
        target_lang_code = self.target_languages.get(target_lang_name)

        # Check if languages are valid before creating translator
        if not source_lang_code or not target_lang_code:
            self.translation_output.setPlaceholderText("Invalid source or target language selected.")
            return

        self.translator = Translator(
            model_size=model_size,
            latency_mode="Balanced",
            source_language=source_lang_code,
            target_language=target_lang_code
        )

        self.translator.translation_ready.connect(self._update_translation)
        self.translator.model_loading_started.connect(self._on_model_loading_started)
        self.translator.model_loading_finished.connect(self._on_model_loading_finished)
        
        self.translator.start()

    def _on_source_language_change(self, lang_name):
        source_lang_code = WHISPER_LANGUAGES.get(lang_name)
        if source_lang_code:
            # Remember the current target language
            current_target = self.target_language_combo.currentText()

            # Update target languages
            self.target_languages = get_supported_languages(source_lang_code)

            # Block signals while repopulating
            self.target_language_combo.blockSignals(True)
            self.target_language_combo.clear()
            self.target_language_combo.addItems(self.target_languages.keys())

            # Restore the previous selection if possible
            if current_target in self.target_languages:
                self.target_language_combo.setCurrentText(current_target)
            
            self.target_language_combo.blockSignals(False)

            # Manually trigger the handler to update the translator
            self._on_target_language_change(self.target_language_combo.currentText())

    def _on_target_language_change(self, lang_name):
        if not lang_name: # If the combo is empty, do nothing
            return
            
        pass # No longer need to do anything here automatically

    @pyqtSlot(np.ndarray, int)
    def _on_data_ready(self, data, sample_rate):
        if sample_rate != SAMPLE_RATE:
            data = resampy.resample(data, sr_orig=sample_rate, sr_new=SAMPLE_RATE)
        self.translator.add_audio_chunk(data)

    @pyqtSlot(str)
    def _update_translation(self, text):
        self.translation_output.append(text)

    @pyqtSlot(str)
    def _on_model_loading_started(self, message):
        self.translation_output.setPlaceholderText(message)

    @pyqtSlot()
    def _on_model_loading_finished(self):
        self.translation_output.setPlaceholderText("Listening...")

    def save_settings(self):
        settings = {
            "model_size": self.model_size_combo.currentText(),
            "source_language": self.source_language_combo.currentText(),
            "target_language": self.target_language_combo.currentText(),
        }
        with open("settings.json", "w") as f:
            json.dump(settings, f)

    def load_settings(self):
        try:
            with open("settings.json", "r") as f:
                settings = json.load(f)
        except FileNotFoundError:
            settings = {}

        # Block signals to set initial state without triggering premature recreation
        self.model_size_combo.blockSignals(True)
        self.source_language_combo.blockSignals(True)
        self.target_language_combo.blockSignals(True)

        self.model_size_combo.setCurrentText(settings.get("model_size", "tiny"))
        self.source_language_combo.setCurrentText(settings.get("source_language", "English"))
        
        # Unblock signals
        self.model_size_combo.blockSignals(False)
        self.source_language_combo.blockSignals(False)
        self.target_language_combo.blockSignals(False)
        
        # Manually trigger the creation of the translator with the loaded settings
        # Populate the UI from settings
        self._on_source_language_change(self.source_language_combo.currentText())
        target_lang = settings.get("target_language", "")
        if target_lang in self.target_languages:
            self.target_language_combo.setCurrentText(target_lang)
        
        # Create the initial translator
        self._recreate_translator()

    def closeEvent(self, event):
        self.save_settings()
        print("Closing application...")
        if hasattr(self, 'recorder') and self.recorder:
            self.recorder.stop()
        if hasattr(self, 'translator') and self.translator:
            self.translator.stop()
        
        event.accept()

    def mousePressEvent(self, event):
        self.oldPos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self.oldPos:
            delta = event.globalPosition().toPoint() - self.oldPos
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.oldPos = event.globalPosition().toPoint()

def main():
    app = QApplication(sys.argv)
    translator = TransparentTranslator()
    translator.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()