from fastapi import APIRouter

from OS.OSControllerFactory import create_os_controller

router = APIRouter()


@router.get("/audio")
def switch_audio_device():
    os_controller = create_os_controller()
    os_controller.use_next_audio_device()

    return {"message": "Switched to the next audio device."}


@router.post("/audio/increase-volume")
def increase_volume():
    os_controller = create_os_controller()
    os_controller.increase_volume()

    return {"message": "Increased volume."}


@router.post("/audio/decrease-volume")
def decrease_volume():
    os_controller = create_os_controller()
    os_controller.decrease_volume()

    return {"message": "Decreased volume."}


@router.post("/audio/mute-volume")
def mute_volume():
    os_controller = create_os_controller()
    os_controller.mute_volume()

    return {"message": "Muted volume."}


@router.get("/audio/muted-status")
def mute_status():
    os_controller = create_os_controller()
    muted = os_controller.get_muted_status()

    return {"muted": muted}


@router.get("/audio/current-volume")
def get_current_volume():
    os_controller = create_os_controller()
    current_volume = os_controller.get_current_volume()

    return {"current_volume": current_volume}
