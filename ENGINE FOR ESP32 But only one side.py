import monitorcontrol
import mss
import numpy as np
from time import sleep
from monitorcontrol.vcp.vcp_abc import VCPError
import serial

##### For my monitor TODO: make code for all sides 
def send_esp32_color(esp, r, g, b):
    esp.write(f"{int(r)},{int(g)},{int(b)}\n".encode())

names_of_all_avaliable_monitors = []
def read_monitor_model(monitor):
    for attempt in range(3):
        try:
            with monitor:
                capabilities = monitor.get_vcp_capabilities()
            return capabilities.get("model", "")
        except VCPError as error:
            if attempt == 2:
                print(f"Could not read monitor name: {error}")
                return ""
            sleep(0.1)

#name run_omen_effect is from before
def run_omen_effect(
    monitor_name, screen_number, regions,
    stop_event, vibrance=0.65, output="esp32"
):
    if output == "esp32":
        return run_esp32_effect(
            monitor_name, screen_number, regions,
            stop_event, vibrance
        )
    target_model = monitor_name.strip().casefold()

    if target_model != "omen x 25f":
        raise RuntimeError(
            "RGB output is currently supported only on OMEN X 25f."
        )
    omen = None
    for monitor in monitorcontrol.get_monitors():
        with monitor:
            model = monitor.get_vcp_capabilities().get("model", "")
        if model.strip().casefold() == target_model:
            omen = monitor
            break
    if omen is None:
        raise RuntimeError("OMEN monitor was not found.")

    with mss.mss() as capture:
        if not 1 <= screen_number < len(capture.monitors):
            raise RuntimeError("Capture screen was not found.")

        display = capture.monitors[screen_number]
        last_rgb = None

        while not stop_event.is_set():
            colors = read_output_colors(
                capture, display, regions, vibrance=vibrance
            )

            rgb = colors[4]

            if rgb != last_rgb and not stop_event.is_set():
                send_omen_bottom(omen, colors)
                last_rgb = rgb

            stop_event.wait(0.15)

#For esp32 TODO: check if monitor_name is really needed here forgot the idea...
def run_esp32_effect(
    monitor_name, screen_number, regions,
    stop_event, vibrance=0.65
):
    with serial.Serial("COM3", 115200, write_timeout=1) as esp:
        try:
            sleep(2)

            with mss.mss() as capture:
                if not 1 <= screen_number < len(capture.monitors):
                    raise RuntimeError("Capture screen was not found.")

                display = capture.monitors[screen_number]
                last_rgb = None

                while not stop_event.is_set():
                    colors = read_output_colors(
                        capture, display, regions,
                        vibrance=vibrance
                    )

                    rgb = colors.get(4)

                    if rgb is None and colors:
                        rgb = tuple(
                            np.mean(
                                list(colors.values()),
                                axis=0
                            ).round().astype(int)
                        )

                    if rgb is not None and rgb != last_rgb:
                        send_esp32_color(esp, *rgb)
                        last_rgb = rgb

                    stop_event.wait(0.15)

        finally:
            send_esp32_color(esp, 0, 0, 0)

#List The Monitors

def list_monitors():
    names_of_all_avaliable_monitors.clear()

    for monitor in monitorcontrol.get_monitors():
        model = read_monitor_model(monitor)
        if model:
            names_of_all_avaliable_monitors.append(model)


#Up the Vibrance < 

def average_rgb(pixels, vibrance=0.65):
    rgb = pixels[:, :, :3][:, :, ::-1].reshape(-1, 3).astype(float)
    accurate = rgb.mean(axis=0)

    saturation = rgb.max(axis=1) - rgb.min(axis=1)
    colorful = (saturation >= 35) & (rgb.max(axis=1) >= 40)

    if colorful.mean() >= 0.02:
        color = np.average(
            rgb[colorful], axis=0, weights=saturation[colorful]
        )
        gray = color.mean()
        expressive = np.clip(gray + (color - gray) * 1.5, 0, 255)
    else:
        expressive = accurate * 0.2

    result = (1 - vibrance) * accurate + vibrance * expressive
    return tuple(int(round(channel)) for channel in result)



def read_output_colors(capture, display, regions, vibrance=0.65):
    frame = np.array(capture.grab(display))
    height, width = frame.shape[:2]
    colors = {}

    for output_id, (x, y, w, h) in regions.items():
        left = min(width - 1, int(x * width))
        top = min(height - 1, int(y * height))
        right = min(width, max(left + 1, round((x + w) * width)))
        bottom = min(height, max(top + 1, round((y + h) * height)))

        pixels = frame[top:bottom:4, left:right:4]
        colors[output_id] = average_rgb(pixels, vibrance=vibrance)

    return colors



#Send to omen build in light

def send_omen_bottom(monitor, colors):
    rgb = colors.get(4)
    if rgb is None:
        return

    with monitor:
        for code, value in zip((0xE5, 0xE8, 0xEA), rgb):
            monitor.vcp.set_vcp_feature(code, value)
    
list_monitors()