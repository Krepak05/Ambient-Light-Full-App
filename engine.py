import monitorcontrol

names_of_all_avaliable_monitors = []
#LIST THE PLUGGED MONITORS
def list_monitors():
    list_of_monitors = monitorcontrol.get_monitors()
    for monitor in list_of_monitors:
        with monitor:
            monitro_capabilities = monitor.get_vcp_capabilities()
            names_of_all_avaliable_monitors.append(monitro_capabilities.get("model", "Unknown monitor"))
    print(monitro_capabilities)
    
list_monitors()