import logging

from PySide6.QtCore import QObject, QThread, Signal, Slot
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QWidget,
)

from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import TranslationPayload, TranslationRequest
from zabavytranslator.infrastructure.shared import start_translation

gui_logger = logging.getLogger("zabavytranslator.gui")


class TranslationWorker(QObject):
    finished = Signal(object)
    failed = Signal(str)

    def __init__(self, payload: TranslationPayload) -> None:
        super().__init__()
        self.payload = payload

    @Slot()
    def run(self) -> None:
        try:
            start_translation(self.payload, gui_logger)
            self.finished.emit(self.payload)
        except Exception as err:
            gui_logger.exception("GUI translation failed")
            self.failed.emit(str(err))


class MainWindow(QMainWindow):
    def __init__(self, name: str, title: str) -> None:
        super().__init__()
        self.name: str = name
        self.title: str = title
        self.worker_thread: QThread | None = None
        self.worker: TranslationWorker | None = None
        self.setWindowTitle(self.title or self.name)
        self.resize(900, 600)
        self._build_ui()

    def _build_ui(self) -> None:
        central = QWidget(self)
        layout = QGridLayout(central)

        self.source_input = QComboBox()
        self.targets_input = QLineEdit("es")
        self.device_input = QLineEdit("cpu")
        self.text_input = QPlainTextEdit()
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.status_label = QLabel("Ready")
        self.translate_button = QPushButton("Translate")

        language_codes = [lang.value for lang in LanguageType]
        self.source_input.addItems(language_codes)
        source_index = self.source_input.findText(LanguageType.English.value)
        if source_index >= 0:
            self.source_input.setCurrentIndex(source_index)

        self.targets_input.setPlaceholderText("es,fr,de")
        self.device_input.setPlaceholderText("cpu or cuda")
        self.text_input.setPlaceholderText("Text to translate...")

        layout.addWidget(QLabel("Source"), 0, 0)
        layout.addWidget(self.source_input, 0, 1)
        layout.addWidget(QLabel("Targets (comma-separated)"), 0, 2)
        layout.addWidget(self.targets_input, 0, 3)

        layout.addWidget(QLabel("Device"), 1, 0)
        layout.addWidget(self.device_input, 1, 1)

        layout.addWidget(QLabel("Input text"), 2, 0, 1, 4)
        layout.addWidget(self.text_input, 3, 0, 1, 4)

        actions = QHBoxLayout()
        actions.addWidget(self.translate_button)
        actions.addWidget(self.status_label)
        actions.addStretch(1)
        layout.addLayout(actions, 4, 0, 1, 4)

        layout.addWidget(QLabel("Result"), 5, 0, 1, 4)
        layout.addWidget(self.output, 6, 0, 1, 4)

        self.translate_button.clicked.connect(self._on_translate)
        self.setCentralWidget(central)

    @Slot()
    def _on_translate(self) -> None:
        text = self.text_input.toPlainText().strip()
        targets_raw = self.targets_input.text().strip()
        source_raw = self.source_input.currentText().strip().lower()
        device = self.device_input.text().strip() or None

        if not text:
            QMessageBox.warning(self, self.title, "Input text is required.")
            return
        if not targets_raw:
            QMessageBox.warning(self, self.title, "At least one target language is required.")
            return

        try:
            targets = [
                LanguageType(code.strip().lower())
                for code in targets_raw.split(",")
                if code.strip()
            ]
            source = LanguageType(source_raw)
        except ValueError as err:
            QMessageBox.warning(self, self.title, f"Invalid language selection: {err}")
            return
        if not targets:
            QMessageBox.warning(self, self.title, "At least one target language is required.")
            return

        payload = TranslationPayload(
            request=TranslationRequest(text=text, source=source, targets=targets, device=device)
        )
        self._start_translation(payload)

    def _start_translation(self, payload: TranslationPayload) -> None:
        self.translate_button.setEnabled(False)
        self.status_label.setText("Translating...")
        self.output.clear()

        self.worker_thread = QThread(self)
        self.worker = TranslationWorker(payload)
        self.worker.moveToThread(self.worker_thread)
        self.worker_thread.started.connect(self.worker.run)
        self.worker.finished.connect(self._on_finished)
        self.worker.failed.connect(self._on_failed)
        self.worker.finished.connect(self.worker_thread.quit)
        self.worker.failed.connect(self.worker_thread.quit)
        self.worker_thread.finished.connect(self.worker.deleteLater)
        self.worker_thread.finished.connect(self.worker_thread.deleteLater)
        self.worker_thread.finished.connect(self._on_thread_finished)
        self.worker_thread.start()

    @Slot(object)
    def _on_finished(self, payload: TranslationPayload) -> None:
        lines = [f"[{payload.request.source.value}] {payload.request.text}", ""]
        for entry in payload.result.values():
            lines.append(f"[{entry.target.value}] {entry.result}")
        self.output.setPlainText("\n".join(lines))
        self.status_label.setText("Done")

    @Slot(str)
    def _on_failed(self, message: str) -> None:
        self.status_label.setText("Error")
        QMessageBox.critical(self, self.title, message)

    @Slot()
    def _on_thread_finished(self) -> None:
        self.translate_button.setEnabled(True)
        self.worker_thread = None
        self.worker = None


def start_gui_window(name: str, title: str, log_level: int = logging.INFO) -> int:
    gui_logger.setLevel(log_level)
    existing = QApplication.instance()
    app = existing if isinstance(existing, QApplication) else QApplication([])
    window = MainWindow(name, title)
    window.show()
    if existing is None:
        return app.exec()
    return 0
