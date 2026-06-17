"""
Web Sources View for Unified Diagnosis System

This module implements the web sources view, displaying and managing web pages
collected for diagnostic purposes. Users can add, remove, and clear web sources.
"""

from PyQt6.QtWidgets import (
    QWidget, QDialog, QVBoxLayout, QLabel, QTableWidget, 
    QPushButton, QHBoxLayout, QTableWidgetItem, QHeaderView,
    QGroupBox, QTextEdit, QLineEdit, QDialogButtonBox, QFormLayout,
    QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal


class AddWebSourceDialog(QDialog):
    """Dialog for adding a new web source"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Añadir Fuente Web")
        self.setMinimumSize(500, 350)
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout()
        
        # Info label
        info = QLabel(
            "Introduzca los datos de la fuente web. "
            "El resumen es el texto que se enviará como contexto al LLM para mejorar el diagnóstico."
        )
        info.setWordWrap(True)
        info.setStyleSheet("color: #666; margin-bottom: 8px;")
        layout.addWidget(info)
        
        # Form fields
        form_layout = QFormLayout()
        
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Ej: Foro de seguridad informática")
        form_layout.addRow("Título:", self.title_input)
        
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Ej: https://ejemplo.com/articulo-seguridad")
        form_layout.addRow("URL:", self.url_input)
        
        self.summary_input = QTextEdit()
        self.summary_input.setPlaceholderText(
            "Escriba aquí el resumen o contenido relevante de la fuente web.\n"
            "Este texto se utilizará como contexto para el diagnóstico IA."
        )
        self.summary_input.setMinimumHeight(120)
        form_layout.addRow("Resumen/Contenido:", self.summary_input)
        
        layout.addLayout(form_layout)
        
        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self._validate_and_accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
    
    def _validate_and_accept(self):
        """Validate input and accept the dialog"""
        title = self.title_input.text().strip()
        url = self.url_input.text().strip()
        summary = self.summary_input.toPlainText().strip()
        
        if not title:
            QMessageBox.warning(self, "Campo requerido", "El título es obligatorio.")
            self.title_input.setFocus()
            return
        
        if not url:
            QMessageBox.warning(self, "Campo requerido", "La URL es obligatoria.")
            self.url_input.setFocus()
            return
        
        if not summary:
            QMessageBox.warning(
                self, "Campo requerido",
                "El resumen es obligatorio. Este texto se enviará como contexto al LLM."
            )
            self.summary_input.setFocus()
            return
        
        self.accept()
    
    def get_source_data(self) -> dict:
        """Return the entered source data as a dict"""
        return {
            "title": self.title_input.text().strip(),
            "url": self.url_input.text().strip(),
            "summary": self.summary_input.toPlainText().strip(),
        }


class WebSourcesView(QWidget):
    """View for displaying and managing collected web sources"""
    
    # Signals for communicating with the controller
    add_web_source_clicked = pyqtSignal(dict)   # {title, url, summary}
    remove_web_source_clicked = pyqtSignal(int)  # index
    clear_web_sources_clicked = pyqtSignal()
    navigate_to_symptoms = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(700, 550)
        self._source_data = []  # Store full source data for removal
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Fuentes Web Utilizadas en el Diagnóstico")
        title.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(title)
        
        # Info
        info_label = QLabel(
            "Añada fuentes web con su resumen para proporcionar contexto adicional al LLM. "
            "El resumen es lo que se enviará como contexto para generar un mejor diagnóstico."
        )
        info_label.setStyleSheet("color: #666;")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        
        # Action buttons
        action_layout = QHBoxLayout()
        
        self.btn_add = QPushButton("➕ Añadir Fuente")
        self.btn_add.setStyleSheet("""
            QPushButton {
                background-color: #1976D2;
                color: white;
                font-weight: bold;
                padding: 8px 16px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #1565C0; }
        """)
        self.btn_add.clicked.connect(self._on_add_clicked)
        action_layout.addWidget(self.btn_add)
        
        self.btn_remove = QPushButton("🗑️ Eliminar")
        self.btn_remove.setStyleSheet("""
            QPushButton {
                background-color: #F44336;
                color: white;
                font-weight: bold;
                padding: 8px 16px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #D32F2F; }
        """)
        self.btn_remove.clicked.connect(self._on_remove_clicked)
        action_layout.addWidget(self.btn_remove)
        
        self.btn_clear = QPushButton("🧹 Limpiar Todo")
        self.btn_clear.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                font-weight: bold;
                padding: 8px 16px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #F57C00; }
        """)
        self.btn_clear.clicked.connect(self._on_clear_clicked)
        action_layout.addWidget(self.btn_clear)
        
        action_layout.addStretch()
        layout.addLayout(action_layout)
        
        # Table of sources
        self.sources_table = QTableWidget()
        self.sources_table.setColumnCount(4)
        self.sources_table.setHorizontalHeaderLabels(["Título", "URL", "Resumen", "Fecha"])
        self.sources_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.sources_table.setAlternatingRowColors(True)
        self.sources_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.sources_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.sources_table)
        
        # Preview of content
        preview_group = QGroupBox("Vista Previa")
        preview_layout = QVBoxLayout()
        
        self.preview_edit = QTextEdit()
        self.preview_edit.setReadOnly(True)
        self.preview_edit.setMaximumHeight(100)
        self.preview_edit.setPlaceholderText(
            "Seleccione una fila para ver más detalles..."
        )
        preview_layout.addWidget(self.preview_edit)
        
        preview_group.setLayout(preview_layout)
        layout.addWidget(preview_group)
        
        # Button to navigate back
        btn_layout = QHBoxLayout()
        btn_back = QPushButton("← Volver a Síntomas")
        btn_back.setStyleSheet("""
            QPushButton {
                background-color: #757575;
                color: white;
                font-weight: bold;
                padding: 8px 16px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #616161; }
        """)
        btn_back.clicked.connect(self.navigate_to_symptoms.emit)
        btn_layout.addWidget(btn_back)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
        
        # Connect selection for preview
        self.sources_table.itemSelectionChanged.connect(self._on_selection_changed)
    
    def _on_add_clicked(self):
        """Open dialog to add a new web source"""
        dialog = AddWebSourceDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            source_data = dialog.get_source_data()
            self.add_web_source_clicked.emit(source_data)
    
    def _on_remove_clicked(self):
        """Remove the selected web source"""
        selected = self.sources_table.selectedItems()
        if not selected:
            QMessageBox.information(self, "Seleccionar fila", "Seleccione una fila para eliminar.")
            return
        
        row = selected[0].row()
        if row < len(self._source_data):
            reply = QMessageBox.question(
                self,
                "Confirmar eliminación",
                f"¿Eliminar la fuente '{self._source_data[row].title}'?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.remove_web_source_clicked.emit(row)
    
    def _on_clear_clicked(self):
        """Clear all web sources"""
        reply = QMessageBox.question(
            self,
            "Confirmar",
            "¿Está seguro de que desea eliminar todas las fuentes web?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.clear_web_sources_clicked.emit()
    
    def _on_selection_changed(self):
        """Handle the selection change"""
        selected = self.sources_table.selectedItems()
        if selected:
            # Get the selected row
            row = selected[0].row()
            # Column 2 is the summary
            summary_item = self.sources_table.item(row, 2)
            if summary_item:
                self.preview_edit.setPlainText(summary_item.text())
    
    def set_web_sources(self, sources: list):
        """
        Display the web sources.
        
        Args:
            sources: List of WebSource (dataclass)
        """
        self.sources_table.setRowCount(0)
        self._source_data = list(sources)  # Keep a reference for removal
        self.preview_edit.clear()
        
        if not sources:
            self.sources_table.setRowCount(1)
            self.sources_table.setItem(0, 0, QTableWidgetItem("Sin fuentes web — añada una con el botón 'Añadir Fuente'"))
            self.sources_table.setItem(0, 1, QTableWidgetItem("-"))
            self.sources_table.setItem(0, 2, QTableWidgetItem("-"))
            self.sources_table.setItem(0, 3, QTableWidgetItem("-"))
            return
        
        for source in sources:
            row = self.sources_table.rowCount()
            self.sources_table.insertRow(row)
            
            # Title
            self.sources_table.setItem(row, 0, QTableWidgetItem(source.title))
            
            # URL
            self.sources_table.setItem(row, 1, QTableWidgetItem(source.url))
            
            # Summary (truncate if too long for display, but keep full text for preview)
            summary = source.summary[:200] + "..." if len(source.summary) > 200 else source.summary
            self.sources_table.setItem(row, 2, QTableWidgetItem(source.summary))
            
            # Date
            self.sources_table.setItem(row, 3, QTableWidgetItem(source.accessed_date))

__all__ = ['WebSourcesView', 'AddWebSourceDialog']