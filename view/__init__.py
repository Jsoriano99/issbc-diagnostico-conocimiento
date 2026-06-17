"""
View Package for Unified Diagnosis System

This package contains all the user interface views for the unified diagnosis system.
The views are organized into a Model-View-Controller (MVC) architecture where
views are responsible for presenting data and collecting user input.
"""

from .main_window import MainWindow
from .symptoms_view import SymptomsView
from .hypothesis_view import HypothesisView
from .diagnosis_view import DiagnosisView
from .justification_view import JustificationView
from .pdf_view import PdfView
from .web_sources_view import WebSourcesView

__all__ = [
    'MainWindow',
    'SymptomsView',
    'HypothesisView',
    'DiagnosisView',
    'JustificationView',
    'PdfView',
    'WebSourcesView'
]
