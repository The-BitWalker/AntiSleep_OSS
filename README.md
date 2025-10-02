# AntiSleep - Mouse Movement Automation Tool

## Overview

AntiSleep is a Python application that allows users to draw custom mouse movement patterns on a canvas and then automate those movements to prevent computer sleep mode. This tool is useful for keeping systems active during long-running processes or presentations.

## Features

- **Interactive Drawing Canvas**: Draw custom patterns with your mouse
- **Save/Load Functionality**: Save drawings as JSON files and reload them later
- **Automated Mouse Movement**: Mouse follows your drawn pattern continuously
- **Background Operation**: GUI can be hidden while mouse movement continues
- **Control Mechanism**: Hold Control key for 2 seconds to stop automation and restore GUI
- **Cross-platform Compatibility**: Works on Windows, macOS, and Linux

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Required Dependencies

Install the following Python packages using pip:

```bash
pip install PyQt6 pyautogui keyboard
```

### Package Descriptions

- **PyQt6**: For creating the graphical user interface
- **pyautogui**: For mouse movement automation and screen size detection
- **keyboard**: For detecting control key presses to stop the automation

## How to Use

### 1. Starting the Application

Run the script using Python:

```bash
python AntiSleep.py
```

### 2. First Time Setup

On first launch, you'll see a welcome dialog explaining the application's features. Click "OK" to proceed.

### 3. Drawing Your Pattern

1. Use your mouse to draw any pattern on the white canvas
2. The pattern will be recorded as a series of line segments
3. You can draw multiple continuous lines to create complex patterns

### 4. Saving Your Drawing

1. Click the "Save Canvas" button
2. Choose a filename (e.g., `my_pattern.json`)
3. Your drawing is saved as a JSON file containing coordinate data

### 5. Loading a Previous Drawing

1. Click the "Load Drawing" button
2. Select a previously saved JSON file
3. Your pattern will be restored on the canvas

### 6. Starting Mouse Automation

1. Ensure you have a drawing on the canvas (you can't start without one)
2. Click "Start Mouse Jiggling"
3. The GUI will hide and mouse movement will begin in the background
4. Your mouse will follow the exact pattern you drew, scaled to screen size

### 7. Stopping Automation

- Hold the **Control key** for 2 seconds
- The automation will stop and the GUI will reappear
- You can then modify your drawing or create a new pattern

### 8. Clearing the Canvas

- Click "Clear Canvas" to remove all drawings and start fresh

## Important Notes

### Customization Options

While not directly configurable in the UI, you can modify these parameters in the code:

- **Movement Speed**: Adjust `move_duration` in `_jiggle_mouse()` method
- **Pause Between Cycles**: Modify `time.sleep(0.5)` for longer/shorter pauses
- **Control Key Timeout**: Change the 2-second threshold in the control detection logic

### Common Issues

1. **Mouse doesn't move**: Ensure you have drawn something on the canvas first
2. **GUI doesn't restore**: Make sure to hold Control for the full 2 seconds
3. **Permission errors**: On macOS, you may need to allow accessibility permissions for mouse automation

### File Format

Drawings are saved as JSON with this structure:
```json
{
  "lines": [
    {
      "start": {"x": 100, "y": 100},
      "end": {"x": 200, "y": 200}
    }
  ]
}
```

## Development

To modify or extend the application:

1. The main class is `DrawingCanvas` extending `QWidget`
2. Drawing logic is in `mousePressEvent`, `mouseMoveEvent`, and `mouseReleaseEvent`
3. Automation logic is in `_jiggle_mouse()` method
4. UI setup is in the `__init__` method

## License

This project is open source and available under the Apache Licence 2.0.

## Author

Created by Niels Coert
