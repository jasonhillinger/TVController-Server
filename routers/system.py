from fastapi import APIRouter, Body

import SettingsController
from OS.OSControllerFactory import create_os_controller

router = APIRouter()


@router.post("/screen")
def set_preferred_screen(screen_number: int = Body(..., embed=True)):
    settings_controller = SettingsController.SettingsController()
    settings_controller.update_setting(["screen_number"], screen_number)

    return {"message": f"Preferred screen set to {screen_number}."}


@router.post("/shutdown")
def shutdown():
    os_controller = create_os_controller()
    os_controller.shutdown(1)

    return {"message": "Shutdown scheduled for 1 minute."}

@router.get("/health")
def health_check():
    return {"status": "healthy"}
