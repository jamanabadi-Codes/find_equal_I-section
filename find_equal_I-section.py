import sys
import numpy as np
from scipy.optimize import minimize, differential_evolution
import warnings
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QGroupBox, QLabel, QLineEdit, QPushButton, QTabWidget, 
                             QTableWidget, QTableWidgetItem, QDoubleSpinBox, QMessageBox,
                             QHeaderView, QTextEdit, QSplitter, QFrame, QDialog, QDialogButtonBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPalette, QColor, QPixmap, QIcon

class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("About I-Section Property Calculator")
        self.setGeometry(100, 100, 600, 500)
        
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("I-Section Property Calculator")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #2c3e50; margin: 10px;")
        layout.addWidget(title)
        
        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Sunken)
        separator.setStyleSheet("color: #7f8c8d;")
        layout.addWidget(separator)
        
        # Developer information
        dev_info = QLabel(
            "Developed by: <b>Javad Amanabadi, PhD</b><br>"
            "PhD in Structural Engineering<br>"
            "Amirkabir University of Technology (Tehran Polytechnique)<br><br>"
            "Email: <a href='mailto:j.amanabadi@aut.ac.ir'>j.amanabadi@aut.ac.ir</a><br>"
            "Email: <a href='mailto:j.amanabadi@gmail.com'>j.amanabadi@gmail.com</a>"
        )
        dev_info.setAlignment(Qt.AlignCenter)
        dev_info.setOpenExternalLinks(True)
        dev_info.setStyleSheet("margin: 10px; color: #34495e;")
        layout.addWidget(dev_info)
        
        # Separator
        separator2 = QFrame()
        separator2.setFrameShape(QFrame.HLine)
        separator2.setFrameShadow(QFrame.Sunken)
        separator2.setStyleSheet("color: #7f8c8d;")
        layout.addWidget(separator2)
        
        # How it works section
        how_it_works = QLabel(
            "<h3>How This Application Works</h3>"
            "<p>This application calculates the optimal dimensions of an I-section based on "
            "target section properties provided by the user.</p>"
            "<p><b>Key Features:</b></p>"
            "<ul>"
            "<li>Accepts various section properties (Area, Moments of Inertia, Section Moduli, etc.)</li>"
            "<li>Uses advanced optimization algorithms to find the best matching dimensions</li>"
            "<li>Allows setting custom bounds for each dimension</li>"
            "<li>Provides detailed comparison between target and calculated properties</li>"
            "<li>Handles missing properties through weighted optimization</li>"
            "</ul>"
            "<p><b>Technical Approach:</b></p>"
            "<p>The application uses a two-stage optimization process:</p>"
            "<ol>"
            "<li>Global optimization with Differential Evolution to explore the solution space</li>"
            "<li>Local refinement with L-BFGS-B method to fine-tune the results</li>"
            "</ol>"
            "<p>The algorithm minimizes the weighted error between target properties and "
            "properties calculated from geometric formulas for I-sections.</p>"
        )
        how_it_works.setWordWrap(True)
        how_it_works.setStyleSheet("margin: 10px; color: #2c3e50;")
        layout.addWidget(how_it_works)
        
        # Separator
        separator3 = QFrame()
        separator3.setFrameShape(QFrame.HLine)
        separator3.setFrameShadow(QFrame.Sunken)
        separator3.setStyleSheet("color: #7f8c8d;")
        layout.addWidget(separator3)
        
        # Version and copyright
        version = QLabel("Version 1.0 | © 08-28-2025 Javad Amanabadi")
        version.setAlignment(Qt.AlignCenter)
        version.setStyleSheet("color: #7f8c8d; margin: 10px;")
        layout.addWidget(version)
        
        # OK button
        buttons = QDialogButtonBox(QDialogButtonBox.Ok)
        buttons.accepted.connect(self.accept)
        layout.addWidget(buttons)

class ISectionCalculatorGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("I-Section Property Calculator")
        self.setGeometry(100, 100, 1000, 600)
        
        # Initialize data structures
        self.target_properties = np.zeros(16)
        self.weights = np.zeros(16)
        self.bounds = [(0.1, 1000.0), (0.1, 1000.0), (0.01, 100.0), (0.01, 100.0), (0.0, 50.0)]
        
        # Input fields dictionary
        self.input_fields = {}
        
        # Property names and units
        self.prop_names = [
            'Area', 'AS2', 'AS3', 'I33', 'I22', 'I23',
            'S33pos', 'S33neg', 'S22pos', 'S22neg',
            'R33', 'R22', 'Z33', 'Z22', 'J', 'Cw'
        ]
        
        self.units = [
            'units²', 'units²', 'units²', 'units⁴', 'units⁴', 'units⁴',
            'units³', 'units³', 'units³', 'units³',
            'units', 'units', 'units³', 'units³', 'units⁴', 'units⁶'
        ]
        
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        self.layout = QVBoxLayout(self.central_widget)
        
        # Create tabs
        self.tabs = QTabWidget()
        self.layout.addWidget(self.tabs)
        
        # Input tab
        self.input_tab = QWidget()
        self.tabs.addTab(self.input_tab, "Input Properties")
        self.setup_input_tab()
        
        # Bounds tab
        self.bounds_tab = QWidget()
        self.tabs.addTab(self.bounds_tab, "Dimension Bounds")
        self.setup_bounds_tab()
        
        # Results tab
        self.results_tab = QWidget()
        self.tabs.addTab(self.results_tab, "Results")
        self.setup_results_tab()
        
        # About tab
        self.about_tab = QWidget()
        self.tabs.addTab(self.about_tab, "About")
        self.setup_about_tab()
        
        
        # Set application style
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 1ex;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QPushButton {
                background-color: #4a86e8;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3a76d8;
            }
            QPushButton:pressed {
                background-color: #2a66c8;
            }
            QTableWidget {
                gridline-color: #d0d0d0;
                background-color: white;
                alternate-background-color: #f8f8f8;
            }
            QHeaderView::section {
                background-color: #e0e0e0;
                padding: 4px;
                border: 1px solid #d0d0d0;
                font-weight: bold;
            }
            QLineEdit {
                padding: 5px;
                border: 1px solid #cccccc;
                border-radius: 3px;
                background-color: white;
            }
            QLineEdit:focus {
                border: 1px solid #4a86e8;
            }
            QDoubleSpinBox {
                padding: 5px;
                border: 1px solid #cccccc;
                border-radius: 3px;
                background-color: white;
            }
        """)
        

    def show_about_dialog(self):
        dialog = AboutDialog(self)
        dialog.exec_()

    def setup_about_tab(self):
        layout = QVBoxLayout(self.about_tab)
        layout.setAlignment(Qt.AlignTop)

        # Title
        title = QLabel("I-Section Property Calculator")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #2c3e50; margin: 20px;")
        layout.addWidget(title)

        # Developer information
        dev_info = QLabel(
            "Developed by: <b>Javad Amanabadi, PhD</b><br>"
            "PhD in Structural Engineering<br>"
            "Amirkabir University of Technology (Tehran Polytechnique)<br><br>"
            "Email: <a href='mailto:j.amanabadi@aut.ac.ir'>j.amanabadi@aut.ac.ir</a><br>"
            "Email: <a href='mailto:j.amanabadi@gmail.com'>j.amanabadi@gmail.com</a>"
        )
        dev_info.setAlignment(Qt.AlignCenter)
        dev_info.setOpenExternalLinks(True)
        dev_info.setStyleSheet("margin: 10px; color: #34495e;")
        layout.addWidget(dev_info)

        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Sunken)
        separator.setStyleSheet("color: #7f8c8d; margin: 10px;")
        layout.addWidget(separator)

        # How it works section
        how_it_works = QTextEdit()
        how_it_works.setReadOnly(True)
        how_it_works.setHtml(
            "<h2>How This Application Works</h2>"
            "<p>This application calculates the optimal dimensions of an I-section based on "
            "target section properties provided by the user.</p>"
            "<h3>Key Features:</h3>"
            "<ul>"
            "<li>Accepts various section properties (Area, Moments of Inertia, Section Moduli, etc.)</li>"
            "<li>Uses advanced optimization algorithms to find the best matching dimensions</li>"
            "<li>Allows setting custom bounds for each dimension</li>"
            "<li>Provides detailed comparison between target and calculated properties</li>"
            "<li>Handles missing properties through weighted optimization</li>"
            "</ul>"
            "<h3>Technical Approach:</h3>"
            "<p>The application uses a two-stage optimization process:</p>"
            "<ol>"
            "<li>Global optimization with Differential Evolution to explore the solution space</li>"
            "<li>Local refinement with L-BFGS-B method to fine-tune the results</li>"
            "</ol>"
            "<p>The algorithm minimizes the weighted error between target properties and "
            "properties calculated from geometric formulas for I-sections.</p>"
            "<h3>Usage Instructions:</h3>"
            "<ol>"
            "<li>Go to the <b>Input Properties</b> tab and enter the known section properties</li>"
            "<li>Optionally, go to the <b>Dimension Bounds</b> tab to set constraints on the dimensions</li>"
            "<li>Click the <b>Calculate Optimal Dimensions</b> button to run the optimization</li>"
            "<li>View the results in the <b>Results</b> tab, which shows the optimized dimensions and property comparisons</li>"
            "</ol>"
        )
        how_it_works.setStyleSheet("background-color: white; border: none;")
        layout.addWidget(how_it_works)

        # Version information
        version = QLabel("Version 1.0 | © 08-28-2025 Javad Amanabadi")
        version.setAlignment(Qt.AlignCenter)
        version.setStyleSheet("color: #7f8c8d; margin: 10px;")
        layout.addWidget(version)
        
        
        
        
       
    def setup_input_tab(self):
        layout = QVBoxLayout(self.input_tab)
        
        # Instructions
        instructions = QLabel("Enter the properties of your section. Leave blank for unknown properties.")
        instructions.setWordWrap(True)
        instructions.setStyleSheet("font-weight: bold; color: #555555; padding: 10px;")
        layout.addWidget(instructions)
        
        # Input grid
        input_grid = QWidget()
        grid_layout = QHBoxLayout(input_grid)
        
        # Create two columns for input fields
        left_column = QWidget()
        right_column = QWidget()
        left_layout = QVBoxLayout(left_column)
        right_layout = QVBoxLayout(right_column)
        
        # Create input fields
        for i, (prop, unit) in enumerate(zip(self.prop_names, self.units)):
            row = QWidget()
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(5, 2, 5, 2)
            
            label = QLabel(f"{prop} ({unit}):")
            label.setMinimumWidth(100)
            row_layout.addWidget(label)
            
            input_field = QLineEdit()
            input_field.setPlaceholderText("Enter value or leave blank")
            row_layout.addWidget(input_field)
            
            self.input_fields[prop] = input_field
            
            # Add to left or right column
            if i < len(self.prop_names) / 2:
                left_layout.addWidget(row)
            else:
                right_layout.addWidget(row)
        
        grid_layout.addWidget(left_column)
        grid_layout.addWidget(right_column)
        
        layout.addWidget(input_grid)
        
        # Calculate button
        self.calculate_btn = QPushButton("Calculate Optimal Dimensions")
        self.calculate_btn.clicked.connect(self.calculate)
        layout.addWidget(self.calculate_btn, alignment=Qt.AlignCenter)
        
    def setup_bounds_tab(self):
        layout = QVBoxLayout(self.bounds_tab)
        
        instructions = QLabel("Set bounds for each dimension. The optimization will search within these ranges.")
        instructions.setWordWrap(True)
        instructions.setStyleSheet("font-weight: bold; color: #555555; padding: 10px;")
        layout.addWidget(instructions)
        
        # Dimension bounds
        dimensions = [
            ("Depth (d)", "units", 0.1, 1000.0),
            ("Flange width (bf)", "units", 0.1, 1000.0),
            ("Flange thickness (tf)", "units", 0.01, 100.0),
            ("Web thickness (tw)", "units", 0.01, 100.0),
            ("Fillet radius (r)", "units", 0.0, 50.0)
        ]
        
        self.bound_widgets = {}
        
        for dim_name, unit, min_val, max_val in dimensions:
            group = QGroupBox(dim_name)
            group_layout = QHBoxLayout(group)
            
            group_layout.addWidget(QLabel("Min:"))
            min_spin = QDoubleSpinBox()
            min_spin.setRange(0, max_val)
            min_spin.setValue(min_val)
            min_spin.setDecimals(4)
            min_spin.setSuffix(f" {unit}")
            group_layout.addWidget(min_spin)
            
            group_layout.addWidget(QLabel("Max:"))
            max_spin = QDoubleSpinBox()
            max_spin.setRange(min_val, max_val * 2)
            max_spin.setValue(max_val)
            max_spin.setDecimals(4)
            max_spin.setSuffix(f" {unit}")
            group_layout.addWidget(max_spin)
            
            self.bound_widgets[dim_name] = (min_spin, max_spin)
            layout.addWidget(group)
        
        layout.addStretch()
        
    def setup_results_tab(self):
        layout = QVBoxLayout(self.results_tab)
        
        # Results section
        results_group = QGroupBox("Optimized Dimensions")
        results_layout = QVBoxLayout(results_group)
        
        self.dimension_results = QTableWidget()
        self.dimension_results.setColumnCount(2)
        self.dimension_results.setHorizontalHeaderLabels(["Dimension", "Value"])
        self.dimension_results.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.dimension_results.setRowCount(5)
        
        dimensions = ["Depth (d)", "Flange width (bf)", "Flange thickness (tf)", 
                     "Web thickness (tw)", "Fillet radius (r)"]
        
        for i, dim in enumerate(dimensions):
            self.dimension_results.setItem(i, 0, QTableWidgetItem(dim))
            self.dimension_results.setItem(i, 1, QTableWidgetItem(""))
        
        results_layout.addWidget(self.dimension_results)
        layout.addWidget(results_group)
        
        # Property comparison section
        comparison_group = QGroupBox("Property Comparison")
        comparison_layout = QVBoxLayout(comparison_group)
        
        self.property_table = QTableWidget()
        self.property_table.setColumnCount(4)
        self.property_table.setHorizontalHeaderLabels(["Property", "Target", "Calculated", "Error (%)"])
        self.property_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.property_table.setRowCount(len(self.prop_names))
        
        for i, prop in enumerate(self.prop_names):
            self.property_table.setItem(i, 0, QTableWidgetItem(f"{prop} ({self.units[i]})"))
            for j in range(1, 4):
                self.property_table.setItem(i, j, QTableWidgetItem(""))
        
        comparison_layout.addWidget(self.property_table)
        layout.addWidget(comparison_group)
        
        # Error display
        self.error_label = QLabel("Final Error: ")
        self.error_label.setStyleSheet("font-weight: bold; color: #d9534f; padding: 10px;")
        layout.addWidget(self.error_label)
        
    def calculate_i_section_properties(self, dimensions):
        """Calculate I-section properties given dimensions."""
        d, bf, tf, tw, r = dimensions
        
        # Ensure dimensions are positive
        d = max(d, 0.1)
        bf = max(bf, 0.1)
        tf = max(tf, 0.01)
        tw = max(tw, 0.01)
        r = max(r, 0.0)
        
        # Area (accounting for fillets)
        A = 2 * bf * tf + (d - 2 * tf) * tw + (4 - np.pi) * r**2
        
        # Improved shear area calculations
        h = d - 2 * tf  # Clear web height
        AS2 = h * tw  # Web area for major axis shear
        AS3 = 2 * bf * tf * (5/6)  # Flange area with shear correction factor
        
        # Moments of inertia
        I33 = (bf * d**3 - (bf - tw) * (d - 2*tf)**3) / 12
        I22 = (2 * tf * bf**3 + (d - 2*tf) * tw**3) / 12
        I23 = 0
        
        # Section moduli
        S33pos = I33 / (d/2) if d > 0 else 0
        S33neg = S33pos
        S22pos = I22 / (bf/2) if bf > 0 else 0
        S22neg = S22pos
        
        # Radii of gyration
        R33 = np.sqrt(I33 / A) if A > 0 else 0
        R22 = np.sqrt(I22 / A) if A > 0 else 0
        
        # Torsional constant (improved formula)
        J = (1/3) * (2 * bf * tf**3 + (d - 2*tf) * tw**3) + 2 * 0.42 * r**4
        
        # Warping constant
        Cw = (I22 * (d - tf)**2) / 4
        
        # Plastic moduli
        Z33 = bf * tf * (d - tf) + (tw * (d - 2*tf)**2) / 4
        Z22 = (tf * bf**2) / 2 + ((d - 2*tf) * tw**2) / 4
        
        return np.array([A, AS2, AS3, I33, I22, I23, 
                        S33pos, S33neg, S22pos, S22neg,
                        R33, R22, Z33, Z22, J, Cw])
    
    def objective_function(self, dimensions, target_properties, weights):
        """Objective function to minimize the difference between calculated and target properties."""
        calculated = self.calculate_i_section_properties(dimensions)
        
        # Avoid division by zero
        with np.errstate(divide='ignore', invalid='ignore'):
            errors = np.where(target_properties != 0, 
                             (calculated - target_properties) / target_properties, 
                             calculated - target_properties)
        
        # Apply weights and square errors
        weighted_errors = weights * errors**2
        
        # Penalize invalid dimensions
        d, bf, tf, tw, r = dimensions
        penalty = 0
        if 2 * tf >= d:  # Flange thickness too large
            penalty += 1000 * (2*tf/d - 1)**2
        if tw >= bf:     # Web thickness too large
            penalty += 1000 * (tw/bf - 1)**2
        if tf <= 0 or tw <= 0 or bf <= 0 or d <= 0:
            penalty += 10000
        
        return np.sum(weighted_errors) + penalty
    
    def find_best_i_section(self, target_properties, weights, bounds):
        """Find the best I-section dimensions that match the target properties."""
        # Use differential evolution for global optimization
        result_de = differential_evolution(
            lambda x: self.objective_function(x, target_properties, weights),
            bounds,
            strategy='best1bin',
            maxiter=1000,
            popsize=15,
            tol=0.01,
            mutation=(0.5, 1),
            recombination=0.7,
            disp=False
        )
        
        # Refine with local optimization
        result_local = minimize(
            self.objective_function,
            result_de.x,
            args=(target_properties, weights),
            bounds=bounds,
            method='L-BFGS-B',
            options={'maxiter': 500, 'ftol': 1e-6, 'disp': False}
        )
        
        return result_local if result_local.fun < result_de.fun else result_de
    
    def calculate(self):
        """Main calculation function triggered by the Calculate button."""
        # Get target properties from input fields
        target_properties = np.zeros(16)
        weights = np.zeros(16)
        known_indices = []
        
        for i, prop in enumerate(self.prop_names):
            value_str = self.input_fields[prop].text().strip()
            if value_str:
                try:
                    target_properties[i] = float(value_str)
                    weights[i] = 1.0
                    known_indices.append(i)
                except ValueError:
                    QMessageBox.warning(self, "Input Error", f"Invalid value for {prop}. Using 0.")
                    target_properties[i] = 0
                    weights[i] = 0
            else:
                target_properties[i] = 0
                weights[i] = 0
        
        # Check if we have at least the essential properties
        essential_props = ['Area', 'I33', 'I22']
        essential_indices = [self.prop_names.index(prop) for prop in essential_props]
        
        if not any(i in known_indices for i in essential_indices):
            reply = QMessageBox.question(
                self, 
                "Warning", 
                "You should provide at least one of Area, I33, or I22 for good results.\nContinue anyway?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.No:
                return
        
        # Increase weights for critical properties if known
        critical_props = [self.prop_names.index(prop) for prop in ['Area', 'I33', 'I22', 'Z33', 'Z22']]
        for i in critical_props:
            if i in known_indices:
                weights[i] = 5.0
        
        # Normalize weights
        if np.sum(weights) > 0:
            weights = weights / np.sum(weights)
        else:
            QMessageBox.warning(self, "Input Error", "No properties provided. Please enter at least one property.")
            return
        
        # Get bounds from the bounds tab
        bounds = []
        dimension_names = ["Depth (d)", "Flange width (bf)", "Flange thickness (tf)", 
                          "Web thickness (tw)", "Fillet radius (r)"]
        
        for dim_name in dimension_names:
            min_spin, max_spin = self.bound_widgets[dim_name]
            bounds.append((min_spin.value(), max_spin.value()))
        
        # Show calculating message
        QMessageBox.information(self, "Calculating", "Optimization in progress. This may take a moment...")
        
        # Find best dimensions
        try:
            result = self.find_best_i_section(target_properties, weights, bounds)
            
            if result.success:
                best_dimensions = result.x
                d, bf, tf, tw, r = best_dimensions
                
                # Update dimension results
                dimensions = ["Depth (d)", "Flange width (bf)", "Flange thickness (tf)", 
                             "Web thickness (tw)", "Fillet radius (r)"]
                values = [d, bf, tf, tw, r]
                
                for i, (dim, val) in enumerate(zip(dimensions, values)):
                    self.dimension_results.setItem(i, 1, QTableWidgetItem(f"{val:.6f}"))
                
                # Calculate properties for the optimized dimensions
                calculated_properties = self.calculate_i_section_properties(best_dimensions)
                
                # Update property comparison table
                for i in range(len(self.prop_names)):
                    self.property_table.setItem(i, 1, QTableWidgetItem(f"{target_properties[i]:.6f}" if weights[i] > 0 else "Not provided"))
                    self.property_table.setItem(i, 2, QTableWidgetItem(f"{calculated_properties[i]:.6f}"))
                    
                    if target_properties[i] != 0 and weights[i] > 0:
                        error = abs(calculated_properties[i] - target_properties[i]) / target_properties[i] * 100
                        self.property_table.setItem(i, 3, QTableWidgetItem(f"{error:.4f}%"))
                    else:
                        self.property_table.setItem(i, 3, QTableWidgetItem("N/A"))
                
                # Update error label
                self.error_label.setText(f"Final Error: {result.fun:.6f}")
                
                # Switch to results tab
                self.tabs.setCurrentIndex(2)
                
            else:
                QMessageBox.critical(self, "Optimization Error", f"Optimization failed: {result.message}")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred during optimization: {str(e)}")

def main():
    # Suppress warnings
    warnings.filterwarnings('ignore')
    
    # Create application
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    # Create and show main window
    window = ISectionCalculatorGUI()
    window.show()
    
    # Run the application
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()