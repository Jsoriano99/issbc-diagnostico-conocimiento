"""
Sistema de Diagnóstico Unificado
Punto de entrada de la aplicación

Arquitectura: Modelo-Vista-Controlador (MVC) Híbrida
Framework: PyQt6
Dominios: Ciberseguridad + Averías de PC
Métodos: CommonKADS (reglas) + LLM (IA)

UI: Ventana única con navegación por sidebar y QStackedWidget
"""

import sys
from PyQt6.QtWidgets import QApplication

from view.main_window import MainWindow
from controller.main_controller import UnifiedDiagnosisController


def main():
    """Función principal de la aplicación"""
    # Crear aplicación Qt
    app = QApplication(sys.argv)
    
    # Configurar estilo
    app.setStyle("Fusion")
    
    # Crear ventana principal (con sidebar + QStackedWidget)
    main_window = MainWindow()
    main_window.show()
    
    # Crear controlador (conecta Vista con Modelo)
    controller = UnifiedDiagnosisController(main_window)
    
    # Asignar controlador a la ventana para conectar señales
    main_window.set_controller(controller)
    
    # Ejecutar aplicación
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())