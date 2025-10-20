# All Python imports go here
import os
import pandas as pd
from kivy.lang import Builder
from kivymd.app import MDApp
# from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.filemanager import MDFileManager
from kivy.properties import StringProperty, BooleanProperty
from math import pi
# from kivy.uix.modalview import ModalView
# from kivy.core.window import Window
# import numpy as np
# from kivy.uix.boxlayout import BoxLayout
# from kivy.uix.button import Button
# from kivy.uix.label import Label
# from kivy.graphics import Color, Rectangle
# from kivy.core.image import Image as CoreImage
# from io import BytesIO
# import matplotlib.pyplot as plt
# import matplotlib
# matplotlib.use('Agg')  # Use non-interactive backend


KV = """
MDBoxLayout:
    orientation: 'vertical'
    padding: "10dp"
    spacing: "10dp"
    canvas.before:
        Color:
            rgba: 1, 1, 1, 1  # White background
        Rectangle:
            pos: self.pos
            size: self.size

    MDBoxLayout:
        size_hint_y: None
        height: "48dp"
        spacing: "10dp"
        MDIconButton:
            icon: "folder"
            on_release: app.open_file_manager()
            pos_hint: {'center_y': 0.5}
            theme_text_color: "Custom"
            text_color: 0, 0, 0, 1  # Black icon color
        MDBoxLayout:
            orientation: 'vertical'
            padding: "10dp"
            spacing: "10dp"
            canvas.before:
                Color:
                    rgba: 1, 1, 1, 1  # White background
                RoundedRectangle:
                    pos: self.pos
                    size: self.size
            TextInput:
                id: file_path_input
                text:""
                multiline: False
                # readonly: True
                size_hint_x: 1

                height: "48dp"
                background_color: 0.9, 0.9, 0.9, 1
                foreground_color: 0.5, 0.5, 0.5, 1  # Grey text when empty
                background_normal: ""
                background_active: ""
                background_disabled: ""
                # padding: ["0dp", "0dp", "0dp", "0dp"]
                hint_text: "Click on the folder icon to load data"
               
            
    MDBoxLayout:
        size_hint_y: None
        height: "48dp"
        spacing: "10dp"
        Label:
            text: "Select Method:"
            halign: "center"
            valign: "middle"
            size_hint_x: 0.3
            color: 0, 0, 0, 1  # Black text color
        BoxLayout:
            size_hint_x: 0.35
            spacing: "5dp"
            CheckBox:
                id: schlumberger_checkbox
                group: 'method_group'
                size_hint_x: None
                width: "30dp"
                on_active: app.select_method('Schlumberger') if self.active else None
                color: 0, 0, 0, 1  # Black checkbox color
            Label:
                text: "Schlumberger"
                halign: "left"
                valign: "middle"
                text_size: self.size
                color: 0, 0, 0, 1  # Black text color
        BoxLayout:
            size_hint_x: 0.35
            spacing: "5dp"
            CheckBox:
                id: wenner_checkbox
                group: 'method_group'
                active: True
                size_hint_x: None
                width: "30dp"
                on_active: app.select_method('Wenner') if self.active else None
                color: 0, 0, 0, 1  # Black checkbox color
            Label:
                text: "Wenner"
                halign: "left"
                valign: "middle"
                text_size: self.size
                color: 0, 0, 0, 1  # Black text color

    ScrollView:
        TextInput:
            id: info_display
            readonly: True
            multiline: True
            background_color: 0.95, 0.95, 0.95, 1  # Light grey background
            foreground_color: 0, 0, 0, 1  # Black text color
            font_name: 'RobotoMono-Regular'
            text: "Welcome! Please select a CSV file to begin."

    MDBoxLayout:
        size_hint_y: None
        height: "48dp"
        spacing: "10dp"
        Button:
            id: run_btn
            text: "RUN"
            background_color: 0.2, 0.6, 1, 1
            color: 1, 1, 1, 1
            on_release: app.run_calculation()
        Button:
            id: cancel_btn
            text: "CANCEL"
            background_color: 0.8, 0.2, 0.2, 1
            color: 1, 1, 1, 1
            on_release: app.cancel_operation()
"""


class MainApp(MDApp):
    selected_method = StringProperty('Wenner')
    df = None
    computation_done = BooleanProperty(False)
    
    def build(self):
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.theme_style = "Light" #"Dark"
        self.title = "UIL-RES-1"  # Set the window title here
        self.manager_open = False
        self.file_manager = None
        self.save_manager = None
        self.plot_save_manager = None
        self.current_save_type = None  # 'csv' or 'plot'
        return Builder.load_string(KV)

    def on_start(self):
        # File manager for opening files
        self.file_manager = MDFileManager(
            exit_manager=self.exit_file_manager,
            select_path=self.select_path,
            preview=False,
        )
        
        # File manager for saving CSV files
        self.save_manager = MDFileManager(
            exit_manager=self.exit_save_manager,
            select_path=self.select_save_path,
            preview=False,
        )
        
       

    def open_file_manager(self):
        if self.file_manager:
            self.file_manager.show(os.path.expanduser("~"))
            self.manager_open = True

    def open_save_manager(self, save_type='csv'):
        self.current_save_type = save_type
        if self.save_manager:
            default_name = "processed_data.csv" if save_type == 'csv' else "resistivity_plot.png"
            self.save_manager.show(os.path.expanduser("~"))
            self.manager_open = True

    def exit_file_manager(self, *args):
        if self.file_manager:
            self.file_manager.close()
        self.manager_open = False

    def exit_save_manager(self, *args):
        if self.save_manager:
            self.save_manager.close()
        self.manager_open = False

    def select_path(self, path):
        if os.path.isdir(path):
            return
        
        self.root.ids.file_path_input.text = path
        self.exit_file_manager()
        self.load_data(path)

    def select_save_path(self, path):
        if os.path.isdir(path):
            # If user selected a directory, append default filename
            default_name = "processed_data.csv" if self.current_save_type == 'csv' else "resistivity_plot.png"
            path = os.path.join(path, default_name)
            self.save_manager.show(path)  # Show again with suggested filename
            return
        
        self.exit_save_manager()
        if self.current_save_type == 'csv':
            self.save_data(path)
        # else:
        #     self.save_plot(path)

    def load_data(self, file_path):
        if not file_path.endswith('.csv'):
            self.update_info("Error: Please select a CSV file.")
            self.df = None
            return

        try:
            self.df = pd.read_csv(file_path)
            self.df.columns = self.df.columns.str.lower()
            
            self.update_info(f"File loaded successfully: {os.path.basename(file_path)}\n\n"
                              f"Columns: {self.df.columns.tolist()}\n"
                              "Data loaded. Ready to run calculations.")
            self.root.ids.run_btn.disabled = False
            self.computation_done = False
        except Exception as e:
            self.update_info(f"Error loading file: {e}")
            self.df = None
            
    def select_method(self, method):
        self.selected_method = method
        if method == 'Wenner':
            self.root.ids.schlumberger_checkbox.active = False
        else:
            self.root.ids.wenner_checkbox.active = False
        self.update_info(f"Method selected: {method}")

    def run_calculation(self):
        if self.df is None:
            self.update_info("Error: No data loaded. Please select a valid CSV file first.")
            return

        self.update_info("Starting calculations...")

        try:
            if self.selected_method == 'Wenner':
                if 'ab_2' not in self.df.columns or 'r' not in self.df.columns:
                    raise ValueError("CSV must have 'AB_2' and R columns for Wenner method.")
                AB = self.df['ab_2']*2
                AB_3 = AB/3
                self.df['AB_3'] = AB_3
                self.df['Geometric_Factor'] = 2 * pi * AB_3
                self.df['Resistivity'] = self.df['Geometric_Factor'] * self.df['r']
            
            elif self.selected_method == 'Schlumberger':
                if 'ab_2' not in self.df.columns or 'mn_2' not in self.df.columns or 'r' not in self.df.columns:
                    raise ValueError("CSV must have 'AB_2', 'MN_2' and R columns for Schlumberger method.")
                
                ab_2 = self.df['ab_2']
                mn_2 = self.df['mn_2']
                self.df['Geometric_Factor'] = pi * (ab_2**2 - mn_2**2) / (2*mn_2)
                self.df['Resistivity'] = self.df['Geometric_Factor'] * self.df['r']

            self.update_info("Geometric Factor and Resistivity calculated successfully.")
            self.computation_done = True
            self.root.ids.run_btn.text = "SAVE CSV"
            # self.root.ids.save_plot_btn.disabled = False
            self.root.ids.run_btn.on_release = self.save_csv_dialog
            
            
        except ValueError as ve:
            self.update_info(f"Calculation Error: {ve}")
        except Exception as e:
            self.update_info(f"An unexpected error occurred: {e}")

    def save_csv_dialog(self):
        """Open file dialog to save CSV"""
        self.open_save_manager('csv')

    
    def save_data(self, save_path):
        """Save CSV data to user-selected location"""
        try:
            self.df.to_csv(save_path, index=False)
            self.update_info(f"Data saved to: {save_path}")
        except Exception as e:
            self.update_info(f"Error saving file: {e}")

    
    def cancel_operation(self):
        """Reset everything to original state"""
        self.update_info("Operation canceled. Resetting...")
        self.df = None
        self.computation_done = False
        self.root.ids.file_path_input.text = ""
        self.root.ids.run_btn.text = "RUN"
        self.root.ids.run_btn.on_release = self.run_calculation
        # self.root.ids.save_plot_btn.disabled = True
        self.root.ids.wenner_checkbox.active = True
        self.root.ids.schlumberger_checkbox.active = False
        self.root.ids.info_display.text = "Welcome! Please select a CSV file to begin."
        # self.update_info("Ready to start over. Please select a CSV file.")

    def update_info(self, message):
        current_text = self.root.ids.info_display.text
        if len(current_text) > 1000:
            self.root.ids.info_display.text = f"> {message}"
        else:
            self.root.ids.info_display.text += f"\n> {message}"

if __name__ == "__main__":
    MainApp().run()