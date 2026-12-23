"""
Main Window for Unified Diagnosis System

This module implements the main window of the unified diagnosis system,
using a QStackedWidget with a navigation sidebar instead of floating dialogs.

Architecture:
- LEFT: Navigation sidebar with step names
- RIGHT: QStackedWidget with all view pages
- Views are persistent QWidgets, not transient QDialogs
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QMessageBox, QStatusBar,
    QMenuBar, QMenu, QSplitter, QStackedWidget, QListWidget,
    QListWidgetItem
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QIcon

from view.symptoms_view import SymptomsView
from view.hypothesis_view import HypothesisView
from view.diagnosis_view import DiagnosisView
from view.justification_view import JustificationView
from view.pdf_view import PdfView
from view.web_sources_view import WebSourcesView


# Page indices — single source of truth
PAGE_SYMPTOMS = 0
PAGE_PDFS = 1
PAGE_WEB_SOURCES = 2
PAGE_HYPOTHESIS = 3
PAGE_DIAGNOSIS = 4
PAGE_JUSTIFICATION = 5

# Sidebar item mapping: (label, page_index, initially_enabled, page_key)
SIDEBAR_ITEMS = [
    ("📋 Síntomas",          PAGE_SYMPTOMS,     True,  "symptoms"),
    ("📄 Fuentes PDF",       PAGE_PDFS,         True,  "pdfs"),
    ("🌐 Fuentes Web",       PAGE_WEB_SOURCES,  True,  "web_sources"),
    ("🔍 Hipótesis",         PAGE_HYPOTHESIS,   False, "hypothesis"),
    ("🏥 Diagnóstico",       PAGE_DIAGNOSIS,     False, "diagnosis"),
    ("📝 Justificación",     PAGE_JUSTIFICATION, False, "justification"),
    ("🧠 CommonKADS",        PAGE_HYPOTHESIS,   False, "commonkads"),  # Shares page with Hipótesis
]

# Stylesheet constants
SIDEBAR_STYLE = """
    QListWidget {
        background-color: #2c3e50;
        border: none;
        outline: none;
        font-size: 14px;
        padding: 4px 0px;
    }
    QListWidget::item {
        color: #ecf0f1;
        padding: 14px 16px;
        border-bottom: 1px solid #34495e;
    }
    QListWidget::item:selected {
        background-color: #3498db;
        color: #ffffff;
        font-weight: bold;
    }
    QListWidget::item:hover:!selected {
        background-color: #34495e;
    }
    QListWidget::item:disabled {
        color: #7f8c8d;
        background-color: transparent;
    }
    QListWidget::item:disabled:hover {
        background-color: transparent;
    }
"""

SIDEBAR_HEADER_STYLE = """
    QLabel {
        color: #ecf0f1;
        font-size: 16px;
        font-weight: bold;
        padding: 12px;
        background-color: #1a252f;
        border-bottom: 2px solid #3498db;
    }
"""

HEADER_BAR_STYLE = """
    QLabel {
        color: #2E7D32;
        font-size: 18px;
        font-weight: bold;
        padding: 10px;
        background-color: #E8F5E9;
        border-radius: 6px;
    }
"""

PAGE_CONTAINER_STYLE = """
    QWidget#pageContainer {
        background-color: #f8f9fa;
    }
"""


class MainWindow(QMainWindow):
    """
    Main window of the unified diagnosis system.
    
    Uses a QSplitter with a navigation sidebar on the left and
    a QStackedWidget on the right for page navigation.
    """
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema de Diagnóstico Unificado")
        self.setMinimumSize(1000, 700)
        self.resize(1200, 750)
        
        # Controller reference (set from main.py)
        self._controller = None
        
        # Build UI
        self._setup_ui()
        self._setup_menu()
        self._setup_style()
    
    def set_controller(self, controller):
        """Set the controller for this window and connect signals"""
        self._controller = controller
        if self._controller:
            self._controller.ollama_status_updated.connect(self.update_ollama_status)
            self._controller.status_updated.connect(self.set_status)
            self._connect_view_signals()
            self._controller.loading_started.connect(self._on_loading_started)
            self._controller.loading_finished.connect(self._on_loading_finished)
    
    def _connect_view_signals(self):
        """Connect all view signals to controller handlers"""
        if not self._controller:
            return
        
        sv = self.symptoms_view
        sv.symptoms_changed.connect(self._controller._on_symptoms_changed)
        sv.evaluate_hypotheses_clicked.connect(self._controller._on_evaluate_hypotheses)
        sv.diagnose_clicked.connect(self._controller._on_diagnose)
        sv.show_justification_clicked.connect(self._controller._on_show_justification)
        sv.show_pdfs_clicked.connect(self._controller._on_show_pdfs)
        sv.show_web_sources_clicked.connect(self._controller._on_show_web_sources)
        sv.mode_changed.connect(self._controller._on_mode_changed)
        sv.knowledge_model_changed.connect(self._controller._on_knowledge_model_changed)
        sv.show_commonkads_clicked.connect(self._controller._on_show_commonkads)
        
        pv = self.pdf_view
        pv.add_pdf_clicked.connect(self._controller._on_add_pdf)
        pv.remove_pdf_clicked.connect(self._controller._on_remove_pdf)
        pv.clear_pdfs_clicked.connect(self._controller._on_clear_pdfs)
        
        wv = self.web_sources_view
        wv.add_web_source_clicked.connect(self._controller._on_add_web_source)
        wv.remove_web_source_clicked.connect(self._controller._on_remove_web_source)
        wv.clear_web_sources_clicked.connect(self._controller._on_clear_web_sources)
        
        # Connect navigation signals from views
        hv = self.hypothesis_view
        hv.navigate_to_symptoms.connect(lambda: self.switch_to_page("symptoms"))
        
        dv = self.diagnosis_view
        dv.navigate_to_symptoms.connect(lambda: self.switch_to_page("symptoms"))
        
        jv = self.justification_view
        jv.navigate_to_symptoms.connect(lambda: self.switch_to_page("symptoms"))
        
        pv.navigate_to_symptoms.connect(lambda: self.switch_to_page("symptoms"))
        wv.navigate_to_symptoms.connect(lambda: self.switch_to_page("symptoms"))
    
    # ================================================================
    # UI Setup
    # ================================================================
    
    def _setup_ui(self):
        """Build the main UI: sidebar + stacked widget"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        central_widget.setLayout(main_layout)
        
        # ── Header bar ──
        header_bar = QHBoxLayout()
        header_bar.setContentsMargins(8, 6, 8, 4)
        
        self.title_label = QLabel("💻 Sistema de Diagnóstico Unificado")
        self.title_label.setStyleSheet(HEADER_BAR_STYLE)
        header_bar.addWidget(self.title_label)
        
        header_bar.addStretch()
        
        # Ollama status badge
        self.ollama_status_label = QLabel("⏳ Conectando...")
        self.ollama_status_label.setStyleSheet("""
            font-size: 11px;
            color: #FF9800;
            font-weight: bold;
            padding: 4px 8px;
            background-color: #FFF3E0;
            border-radius: 4px;
        """)
        header_bar.addWidget(self.ollama_status_label)
        
        main_layout.addLayout(header_bar)
        
        # ── Content: Sidebar + StackedWidget ──
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Sidebar
        sidebar_widget = QWidget()
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)
        sidebar_widget.setLayout(sidebar_layout)
        
        sidebar_header = QLabel("Navegación")
        sidebar_header.setStyleSheet(SIDEBAR_HEADER_STYLE)
        sidebar_layout.addWidget(sidebar_header)
        
        self.sidebar = QListWidget()
        self.sidebar.setStyleSheet(SIDEBAR_STYLE)
        self.sidebar.setFixedWidth(200)
        self.sidebar.setCurrentRow(0)
        
        # Populate sidebar items
        self._sidebar_page_map = {}  # row -> page_index
        self._page_name_to_sidebar_row = {}  # page_key -> sidebar_row (for correct highlighting when pages share indices)
        for i, (label, page_idx, enabled, page_key) in enumerate(SIDEBAR_ITEMS):
            item = QListWidgetItem(label)
            item.setSizeHint(QSize(180, 48))
            if not enabled:
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEnabled)
            self.sidebar.addItem(item)
            row = self.sidebar.count() - 1
            self._sidebar_page_map[row] = page_idx
            self._page_name_to_sidebar_row[page_key] = row
        
        self.sidebar.currentRowChanged.connect(self._on_sidebar_row_changed)
        sidebar_layout.addWidget(self.sidebar)
        
        sidebar_widget.setStyleSheet("background-color: #2c3e50;")
        self.splitter.addWidget(sidebar_widget)
        
        # Stacked widget (pages)
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet(PAGE_CONTAINER_STYLE)
        
        # Create all view pages
        self.symptoms_view = SymptomsView()
        self.pdf_view = PdfView()
        self.web_sources_view = WebSourcesView()
        self.hypothesis_view = HypothesisView()
        self.diagnosis_view = DiagnosisView()
        self.justification_view = JustificationView()
        
        # Add pages in order (must match PAGE_* constants)
        self.stacked_widget.addWidget(self.symptoms_view)      # 0
        self.stacked_widget.addWidget(self.pdf_view)            # 1
        self.stacked_widget.addWidget(self.web_sources_view)    # 2
        self.stacked_widget.addWidget(self.hypothesis_view)     # 3
        self.stacked_widget.addWidget(self.diagnosis_view)      # 4
        self.stacked_widget.addWidget(self.justification_view)  # 5
        
        self.splitter.addWidget(self.stacked_widget)
        
        # Set splitter sizes: sidebar 200, main content gets the rest
        self.splitter.setSizes([200, 800])
        self.splitter.setStretchFactor(0, 0)
        self.splitter.setStretchFactor(1, 1)
        
        main_layout.addWidget(self.splitter, 1)
        
        # ── Status bar ──
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Sistema listo. Seleccione síntomas y comience el diagnóstico.")
        
        # Status label in header
        self.status_label = QLabel("Listo")
        self.status_label.setStyleSheet("""
            font-size: 11px;
            color: #4CAF50;
            font-weight: bold;
        """)
    
    def _setup_menu(self):
        """Set up the application menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("Archivo")
        
        action_exit = file_menu.addAction("Salir")
        action_exit.triggered.connect(self.close)
        
        # View menu — navigate to pages
        view_menu = menubar.addMenu("Ver")
        
        page_actions = [
            ("Síntomas", "symptoms"),
            ("Fuentes PDF", "pdfs"),
            ("Fuentes Web", "web_sources"),
            ("Hipótesis", "hypothesis"),
            ("Diagnóstico", "diagnosis"),
            ("Justificación", "justification"),
            ("CommonKADS", "commonkads"),
        ]
        
        for label, page_name in page_actions:
            action = view_menu.addAction(label)
            action.triggered.connect(lambda checked, name=page_name: self.switch_to_page(name))
        
        # Help menu
        help_menu = menubar.addMenu("Ayuda")
        
        action_about = help_menu.addAction("Acerca de")
        action_about.triggered.connect(self._show_about)
    
    def _setup_style(self):
        """Apply global application stylesheet"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f8f9fa;
            }
            QStatusBar {
                background-color: #2c3e50;
                color: #ecf0f1;
                font-size: 12px;
            }
            QStatusBar QLabel {
                color: #ecf0f1;
            }
            QMenuBar {
                background-color: #2c3e50;
                color: #ecf0f1;
                font-size: 13px;
            }
            QMenuBar::item:selected {
                background-color: #3498db;
            }
            QMenu {
                background-color: #2c3e50;
                color: #ecf0f1;
                border: 1px solid #34495e;
            }
            QMenu::item:selected {
                background-color: #3498db;
            }
        """)
    
    # ================================================================
    # Navigation
    # ================================================================
    
    PAGE_NAMES = {
        "symptoms":       PAGE_SYMPTOMS,
        "pdfs":           PAGE_PDFS,
        "web_sources":    PAGE_WEB_SOURCES,
        "hypothesis":     PAGE_HYPOTHESIS,
        "diagnosis":      PAGE_DIAGNOSIS,
        "justification":  PAGE_JUSTIFICATION,
        "commonkads":     PAGE_HYPOTHESIS,  # Shares HypothesisView with "hypothesis"
    }
    
    def switch_to_page(self, page_name: str):
        """
        Switch to a page by name.
        
        Args:
            page_name: One of "symptoms", "pdfs", "web_sources",
                       "hypothesis", "diagnosis", "justification", "commonkads"
        """
        page_idx = self.PAGE_NAMES.get(page_name)
        if page_idx is not None:
            self.stacked_widget.setCurrentIndex(page_idx)
            # Highlight the correct sidebar row (handles shared pages like commonkads/hypothesis)
            row = self._page_name_to_sidebar_row.get(page_name)
            if row is not None:
                self.sidebar.blockSignals(True)
                self.sidebar.setCurrentRow(row)
                self.sidebar.blockSignals(False)
    
    def _switch_to_index(self, page_idx: int):
        """Switch stacked widget to the given page index and highlight sidebar"""
        self.stacked_widget.setCurrentIndex(page_idx)
        
        # Highlight the corresponding sidebar row
        for row, mapped_idx in self._sidebar_page_map.items():
            if mapped_idx == page_idx:
                self.sidebar.blockSignals(True)
                self.sidebar.setCurrentRow(row)
                self.sidebar.blockSignals(False)
                break
    
    def _on_sidebar_row_changed(self, row: int):
        """Handle sidebar click — switch to the corresponding page"""
        page_idx = self._sidebar_page_map.get(row)
        if page_idx is not None:
            self.stacked_widget.setCurrentIndex(page_idx)
    
    def enable_page(self, page_name: str):
        """
        Enable a sidebar page so the user can click it.
        
        Args:
            page_name: One of "hypothesis", "diagnosis", "justification"
        """
        page_idx = self.PAGE_NAMES.get(page_name)
        if page_idx is None:
            return
        
        for row, mapped_idx in self._sidebar_page_map.items():
            if mapped_idx == page_idx:
                item = self.sidebar.item(row)
                # Re-enable the item
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsEnabled)
                # Style enabled items distinctly
                item.setForeground(Qt.GlobalColor.white)
    
    # ================================================================
    # Loading indicator
    # ================================================================
    
    def _on_loading_started(self):
        """Show loading state in the status bar"""
        self.status_bar.showMessage("⏳ Procesando...")
    
    def _on_loading_finished(self):
        """Clear loading state"""
        pass  # Status will be updated by the specific handlers
    
    # ================================================================
    # About dialog
    # ================================================================
    
    def _show_about(self):
        """Show the about dialog"""
        QMessageBox.about(
            self,
            "Acerca de",
            "Sistema de Diagnóstico Unificado\n\n"
            "Versión 2.0.0\n\n"
            "Combina CommonKADS experto con IA LLM para diagnóstico híbrido.\n\n"
            "Arquitectura MVC con navegación unificada.\n"
            "Soporta ciberseguridad y averías de PC.\n\n"
            "Proyecto académico ISSBC"
        )
    
    # ================================================================
    # View update methods (called by the controller)
    # ================================================================
    
    def update_symptoms_view(self, symptoms: list, mode: str, knowledge_model: str):
        """Update the symptoms view with model state"""
        self.symptoms_view.set_selected_symptoms(symptoms)
        self.symptoms_view.set_mode(mode)
        self.symptoms_view.set_knowledge_model(knowledge_model)
    
    def update_hypothesis_view(self, hypotheses: list, simulated: bool = False):
        """Update the hypothesis view"""
        self.hypothesis_view.set_hypotheses(hypotheses, simulated)
    
    def update_commonkads_results(self, result: dict):
        """Update the CommonKADS results section in the hypothesis view"""
        self.hypothesis_view.update_commonkads_results(result)
    
    def update_diagnosis_view(self, diagnosis):
        """Update the diagnosis view"""
        self.diagnosis_view.set_diagnosis(diagnosis)
    
    def update_justification_view(self, justification: str, symptoms: list, references: list):
        """Update the justification view"""
        self.justification_view.set_justification(justification, symptoms, references)
    
    def update_pdf_view(self, pdf_info: list):
        """Update the PDF view"""
        self.pdf_view.set_pdfs(pdf_info)
    
    def update_web_sources_view(self, sources: list):
        """Update the web sources view"""
        self.web_sources_view.set_web_sources(sources)
    
    # ================================================================
    # Navigation methods (for controller compatibility)
    # ================================================================
    
    def show_symptoms_view(self):
        """Switch to the symptoms page"""
        self.switch_to_page("symptoms")
    
    def show_hypothesis_view(self):
        """Switch to the hypothesis page and enable it"""
        self.enable_page("hypothesis")
        self.switch_to_page("hypothesis")
    
    def show_diagnosis_view(self):
        """Switch to the diagnosis page and enable it"""
        self.enable_page("diagnosis")
        self.switch_to_page("diagnosis")
    
    def show_justification_view(self):
        """Switch to the justification page and enable it"""
        self.enable_page("justification")
        self.switch_to_page("justification")
    
    def show_commonkads_view(self):
        """Switch to the CommonKADS section (inside HypothesisView) and enable it"""
        self.enable_page("commonkads")
        self.enable_page("hypothesis")
        self.switch_to_page("commonkads")
        # Scroll to / emphasize the CommonKADS section within HypothesisView
        self.hypothesis_view.focus_commonkads_section()
    
    def show_pdfs_view(self):
        """Switch to the PDFs page"""
        self.switch_to_page("pdfs")
    
    def show_web_sources_view(self):
        """Switch to the web sources page"""
        self.switch_to_page("web_sources")
    
    # ================================================================
    # Status methods
    # ================================================================
    
    def set_status(self, message: str):
        """Update the status bar message"""
        self.status_bar.showMessage(message)
        self.status_label.setText(message)
        self.status_label.setStyleSheet("""
            font-size: 11px;
            color: #4CAF50;
            font-weight: bold;
        """)
    
    def update_ollama_status(self, status: dict):
        """Update the Ollama status indicator"""
        if status.get("available", False):
            model = status.get("default_model", "gemma3")
            self.ollama_status_label.setText(f"✅ Ollama: {model}")
            self.ollama_status_label.setStyleSheet("""
                font-size: 11px;
                color: #4CAF50;
                font-weight: bold;
                padding: 4px 8px;
                background-color: #E8F5E9;
                border-radius: 4px;
            """)
        else:
            self.ollama_status_label.setText("⚠️ Ollama: Mock (sin IA real)")
            self.ollama_status_label.setStyleSheet("""
                font-size: 11px;
                color: #F44336;
                font-weight: bold;
                padding: 4px 8px;
                background-color: #FFEBEE;
                border-radius: 4px;
            """)
    
    def show_error(self, message: str):
        """Show an error message"""
        QMessageBox.critical(self, "Error", message)
    
    def show_warning(self, message: str):
        """Show a warning message"""
        QMessageBox.warning(self, "Advertencia", message)
    
    def show_info(self, message: str):
        """Show an information message"""
        QMessageBox.information(self, "Información", message)

__all__ = ['MainWindow']