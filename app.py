from PySide6.QtWidgets import QApplication, QLabel, QListWidget, QVBoxLayout, QWidget, QPushButton, QStackedWidget, QGridLayout, QButtonGroup, QHBoxLayout, QMessageBox, QSlider
from PySide6.QtCore import Qt, QThread, Signal
from engine import names_of_all_avaliable_monitors, run_omen_effect
from region_picker import RegionPicker
from threading import Event

app = QApplication([])

# SELECT MONITOR 
pages = QStackedWidget()
window = QWidget()
window.setWindowTitle("Ambient Light")
window.resize(600,450)

window_layout = QVBoxLayout(window)
window_layout.addWidget(pages)#


#SELECT PAGE ############################################
select_page = QListWidget()
select_layout = QVBoxLayout(select_page)
select_layout.addWidget(QLabel("Choose your monitor"))

monitor_list = QListWidget()
monitor_list.addItems(names_of_all_avaliable_monitors)
select_layout.addWidget(monitor_list) 

select_button = QPushButton("Select")
select_button.setEnabled(False)
select_layout.addWidget(select_button)
pages.addWidget(select_page)

#Vibrance Slider<
vibrance_label = QLabel("Vibrance: 65%")
select_layout.addWidget(vibrance_label)

vibrance_slider = QSlider(Qt.Orientation.Horizontal)
vibrance_slider.setRange(0, 100)
vibrance_slider.setValue(65)
vibrance_slider.valueChanged.connect(
    lambda value: vibrance_label.setText(f"Vibrance: {value}%")
)

vibrance_row = QHBoxLayout()
vibrance_row.addWidget(QLabel("Accurate"))
vibrance_row.addWidget(vibrance_slider, stretch=1)
vibrance_row.addWidget(QLabel("Vivid"))
select_layout.addLayout(vibrance_row)



#MODE PAGE #############################################
mode_page = QWidget()
mode_layout = QVBoxLayout(mode_page)

selected_label = QLabel()
mode_layout.addWidget(selected_label)

default_button = QPushButton("Default")
manual_button = QPushButton("Manual")
back_button = QPushButton("Back")

mode_layout.addWidget(default_button)
mode_layout.addWidget(manual_button)
mode_layout.addWidget(back_button)
pages.addWidget(mode_page)



def update_select_button():
    select_button.setEnabled(monitor_list.currentItem() is not None)

def open_mode_page():
    selected_monitor = monitor_list.currentItem().text()
    selected_label.setText(f"Choose a mode for {selected_monitor}")
    pages.setCurrentWidget(mode_page)


def go_back():
    pages.setCurrentWidget(select_page) #lambda TODO


monitor_list.currentItemChanged.connect(update_select_button)
select_button.clicked.connect(open_mode_page)
back_button.clicked.connect(go_back)

def on_monitor_clicked(item):
    selected_label.setText(f"Selected Monitor: {item.text()}")

monitor_list.itemClicked.connect(on_monitor_clicked)

select_button.setObjectName("primaryButton")
select_layout.setSpacing(12)


# MANUAL PAGE ########################################
manual_page = QWidget()
manual_layout = QVBoxLayout(manual_page)
manual_layout.addWidget(QLabel("Capture area"))
manual_layout.addWidget(QLabel("Click and drag inside the box"))

region_picker = RegionPicker()
manual_layout.addWidget(region_picker, stretch=1)

manual_back_button = QPushButton("Back")
manual_layout.addWidget(manual_back_button)
pages.addWidget(manual_page)

manual_button.clicked.connect(lambda: pages.setCurrentWidget(manual_page))
manual_back_button.clicked.connect(lambda: pages.setCurrentWidget(mode_page))

#LIGHT OUTPUT <
output_label = QLabel("Choose LED output")
output_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
manual_layout.addWidget(output_label)

output_grid = QGridLayout()
output_group = QButtonGroup(manual_page)
output_group.setExclusive(True)

output_positions = [
    ("↑ Top", 0, 1),
    ("← Left", 1, 0),
    ("Middle", 1, 1),
    ("Right →", 1, 2),
    ("↓ Bottom", 2, 1),
]

for output_id, (text, row, column) in enumerate(output_positions):
    button = QPushButton(text)
    button.setCheckable(True)
    output_group.addButton(button, output_id)
    output_grid.addWidget(button, row, column)

manual_layout.addLayout(output_grid)

#Position save, Reselect, 
saved_regions = {}
selected_output = None

calibration_status = QLabel()
manual_layout.addWidget(calibration_status)

calibration_actions = QHBoxLayout()
more_button = QPushButton("More calibration")
finish_button = QPushButton("Finish")
calibration_actions.addWidget(more_button)
calibration_actions.addWidget(finish_button)
manual_layout.addLayout(calibration_actions)


def show_output_selection(output_id):
    output_group.setExclusive(False)
    for button in output_group.buttons():
        button.setChecked(output_group.id(button) == output_id)
    output_group.setExclusive(True)


def choose_output(output_id):
    global selected_output

    if output_id in saved_regions:
        answer = QMessageBox.question(
            manual_page,
            "Output already selected",
            "The position is already selected. Do you want to reselect it?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )

        if answer != QMessageBox.StandardButton.Yes:
            show_output_selection(selected_output)
            return

    selected_output = output_id
    calibration_status.clear()

##############################################################WORK HERE
def save_current_region():
    if region_picker.region.isEmpty() or selected_output is None:
        calibration_status.setText("Draw a rectangle and choose an LED output.")
        return False

    x, y, width, height = region_picker.region.getRect()
    picker_width = region_picker.width()
    picker_height = region_picker.height()

    saved_regions[selected_output] = (
        x / picker_width,
        y / picker_height,
        width / picker_width,
        height / picker_height,
    )

    button = output_group.button(selected_output)
    button.setStyleSheet("""
        QPushButton {
            background-color: #742d3b;
            border: 1px solid #d67483;
        }
        QPushButton:checked {
            background-color: #9c3d50;
            border: 2px solid #ffacb7;
        }
    """)
    return True


def more_calibration():
    global selected_output

    if save_current_region():
        region_picker.clear_region()
        selected_output = None
        show_output_selection(None)
        calibration_status.setText("Draw another rectangle and choose its output.")

#Light
class LightingWorker(QThread):
    failed = Signal(str)

    def __init__(self, monitor_name, screen_number, regions, vibrance):
        super().__init__()
        self.monitor_name = monitor_name
        self.screen_number = screen_number
        self.regions = dict(regions)
        self.vibrance = vibrance
        self.stop_event = Event()

    def run(self):
        try:
            run_omen_effect(
                self.monitor_name, self.screen_number,
                self.regions, self.stop_event,
                vibrance=self.vibrance,
            )
        except Exception as error:
            self.failed.emit(str(error))


worker = None


def show_lighting_error(message):
    pages.setCurrentWidget(manual_page)
    calibration_status.setText(message)

worker = None
#####
def finish_calibration():
    global worker

    has_region = not region_picker.region.isEmpty()
    has_output = selected_output is not None

    if has_region or has_output:
        if not save_current_region():
            return

    if 4 not in saved_regions:
        calibration_status.setText("Choose a capture area for Bottom first.")
        return

    if worker is not None and worker.isRunning():
        return

    monitor_name = monitor_list.currentItem().text()
    screen_number = 1

    vibrance = vibrance_slider.value() / 100
    worker = LightingWorker(monitor_name, screen_number, saved_regions, vibrance)
    worker.failed.connect(show_lighting_error)
    stop_button.setEnabled(True)
    pages.setCurrentWidget(running_page)
    worker.start()

#LAST PAGE ###########################################
running_page = QWidget()
running_layout = QVBoxLayout(running_page)

stop_button = QPushButton("Stop program")
stop_button.setObjectName("stopButton")
stop_button.setMinimumSize(180, 54)

running_layout.addWidget(
    stop_button,
    alignment=Qt.AlignmentFlag.AlignCenter,
)
pages.addWidget(running_page)


def stop_program():
    stop_button.setEnabled(False)

    if worker is not None and worker.isRunning():
        worker.finished.connect(return_to_monitors)
        worker.stop_event.set()
    else:
        return_to_monitors()


def return_to_monitors():
    pages.setCurrentWidget(select_page)


def stop_on_exit():
    if worker is not None:
        worker.stop_event.set()
        worker.wait()


app.aboutToQuit.connect(stop_on_exit)


stop_button.clicked.connect(stop_program)






output_group.idClicked.connect(choose_output)
more_button.clicked.connect(more_calibration)
finish_button.clicked.connect(finish_calibration)

#STYLING
window.setStyleSheet("""
    QWidget {
        background-color: #0b101c;
        color: #eef2f8;
        font-family: "Segoe UI";
        font-size: 14px;
        font-weight: 600;
    }

    QLabel {
        background-color: transparent;
        font-size: 16px;
    }

    QListWidget {
        background-color: #111827;
        border: 1px solid #2b3548;
        border-radius: 10px;
        padding: 6px;
    }

    QListWidget::item {
        padding: 12px;
        margin: 2px;
        border: 1px solid transparent;
        border-radius: 7px;
    }

    QListWidget::item:hover {
        background-color: #1b2537;
    }

    QListWidget::item:selected {
        background-color: #25334e;
        border-color: #788dad;
        color: white;
    }

    QPushButton {
        background-color: #1c2639;
        border: 1px solid #34415a;
        border-radius: 8px;
        padding: 9px 16px;
    }

    QPushButton:hover {
        background-color: #2a3750;
    }

    QPushButton#primaryButton {
        background-color: #2b3d5c;
        border-color: #536b8e;
    }

    QPushButton#primaryButton:disabled {
        background-color: #131b2b;
        border-color: #293244;
        color: #8591a5;
    }

    QFrame#regionPicker {
    background-color: #1b2537;
    border: 2px solid #788dad;
    border-radius: 8px;
    }

    QPushButton:checked {
    background-color: #061b3d;
    border-color: #788dad;
    font-weight: bold;
    }

    QPushButton#stopButton {
    background-color: #b83242;
    border: 1px solid #e66c79;
    color: white;
    font-weight: bold;
    }

    QPushButton#stopButton:hover {
    background-color: #cf4050;
    }

""")




window.show()
app.exec()