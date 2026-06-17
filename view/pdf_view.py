"""
PDF View for Unified Diagnosis System

This module implements the PDF management view, allowing users to upload
and manage PDF documents for diagnostic purposes.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QPushButton, QHBoxLayout, QGroupBox, QGridLayout,
    QFileDialog, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal


class PdfView(QWidget):
    """View for managing PDFs (local documents)"""
    
    add_pdf_clicked = pyqtSignal(str)
    remove_pdf_clicked = pyqtSignal(str)
    clear_pdfs_clicked = pyqtSignal()
    navigate_to_symptoms = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(500, 400)
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Documentos PDF Locales")
        title.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(title)
        
        # Info
        info_label = QLabel(
            "Cargue documentos PDF con información técnica para mejorar el diagnóstico."
        )
        info_label.setWordWrap(True)
        info_label.setStyleSheet("color: #666;")
        layout.addWidget(info_label)
        
        # List of PDFs
        self.pdfs_list = QListWidget()
        self.pdfs_list.setAlternatingRowColors(True)
        layout.addWidget(self.pdfs_list)
        
        # Info of selected PDF
        self.info_label = QLabel("Seleccione un PDF para ver sus detalles")
        self.info_label.setStyleSheet("color: #888; font-style: italic;")
        layout.addWidget(self.info_label)
        
        # Buttons
        buttons_layout = QGridLayout()
        
        self.btn_add = QPushButton("Añadir PDF")
        self.btn_add.clicked.connect(self._on_add_clicked)
        buttons_layout.addWidget(self.btn_add, 0, 0)
        
        self.btn_remove = QPushButton("Eliminar")
        self.btn_remove.clicked.connect(self._on_remove_clicked)
        buttons_layout.addWidget(self.btn_remove, 0, 1)
        
        self.btn_clear = QPushButton("Limpiar Todo")
        self.btn_clear.clicked.connect(self._on_clear_clicked)
        buttons_layout.addWidget(self.btn_clear, 1, 0)
        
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
        buttons_layout.addWidget(btn_back, 1, 1)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
    
    def _on_add_clicked(self):
        """Open dialog to select PDF"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Seleccionar archivo PDF",
            "",
            "PDF Files (*.pdf)"
        )
        
        if file_path:
            self.add_pdf_clicked.emit(file_path)
    
    def _on_remove_clicked(self):
        """Remove the selected PDF"""
        current_item = self.pdfs_list.currentItem()
        if current_item:
            # Get the path from the item (stored as data)
            file_path = current_item.data(Qt.ItemDataRole.UserRole)
            if file_path:
                self.remove_pdf_clicked.emit(file_path)
    
    def _on_clear_clicked(self):
        """Clear all PDFs"""
        reply = QMessageBox.question(
            self,
            "Confirmar",
            "¿Está seguro de que desea eliminar todos los PDFs?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.clear_pdfs_clicked.emit()
    
    def set_pdfs(self, pdf_info: list):
        """
        Display the list of PDFs.
        
        Args:
            pdf_info: List of tuples (path, name, size)
        """
        self.pdfs_list.clear()
        
        if not pdf_info:
            self.pdfs_list.addItem("No hay PDFs cargados")
            return
        
        for path, name, size in pdf_info:
            # Format size
            if size < 1024:
                size_str = f"{size} B"
            elif size < 1024 * 1024:
                size_str = f"{size / 1024:.1f} KB"
            else:
                size_str = f"{size / (1024 * 1024):.1f} MB"
            
            item_text = f"{name} ({size_str})"
            item = QListWidgetItem(item_text)
            item.setData(Qt.ItemDataRole.UserRole, path)
            self.pdfs_list.addItem(item)
    
    def show_error(self, message: str):
        """Show an error message"""
        QMessageBox.warning(self, "Error", message)
    
    def show_info(self, message: str):
        """Show an information message"""
        QMessageBox.information(self, "Información", message)

__all__ = ['PdfView']
