from psynet.modular_page import Control

class ColorCubeControl(Control):
    macro = "color_cube"
    external_template = "custom-controls.html"

    def __init__(self, color_hsl, drum_kit, grid_size, initial_pattern=None):
        super().__init__()
        self.color_hsl = color_hsl
        self.drum_kit = drum_kit
        self.grid_size = grid_size
        self.initial_pattern = initial_pattern

    @property
    def metadata(self):
        return {
            "color_hsl": self.color_hsl,
            "drum_kit": self.drum_kit,
            "grid_size": self.grid_size,
            "initial_pattern": self.initial_pattern,
            "style": "margin-bottom: 0; padding-bottom: 0;"
        }

class DrumMachineControl(Control):
    macro = "drum_machine"
    external_template = "custom-controls.html"

    def __init__(self, drum_kit, grid_size, initial_pattern=None):
        super().__init__()
        self.drum_kit = drum_kit
        self.grid_size = grid_size
        self.initial_pattern = initial_pattern

    @property
    def metadata(self):
        return {
            "drum_kit": self.drum_kit,
            "grid_size": self.grid_size,
            "initial_pattern": self.initial_pattern,
            "style": "margin-bottom: 0; padding-bottom: 0;"
        }
