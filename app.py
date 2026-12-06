
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from pathlib import Path

app = FastAPI()

BASE_DIR = Path(__file__).parent

lights = {
    "Bedroom": False,
    "Living Room": False,
    "Kitchen": False,
    "Hallway": False
}


class Command(BaseModel):
    command: str


@app.get("/")
def home():
    return FileResponse(BASE_DIR / "index.html")


@app.get("/api/status")
def status():
    return {"lights": lights}


@app.post("/api/command")
def process_command(data: Command):

    command = data.command.lower().strip()

    if any(word in command for word in ["hello", "hi", "hey"]):
        reply = "Hello! I'm Robo. How can I help?"

    elif "how are you" in command:
        reply = "I'm doing great! Ready to help."

    elif "your name" in command:
        reply = "I'm Robo, your home assistant."

    elif "thank" in command:
        reply = "You're welcome!"

    elif "all" in command and "light" in command:

        if "on" in command:
            for room in lights:
                lights[room] = True
            reply = "All demo lights are ON!"

        elif "off" in command:
            for room in lights:
                lights[room] = False
            reply = "All demo lights are OFF!"

        else:
            reply = "Would you like all lights on or off?"

    else:

        reply = "I'm still learning! Try a light command."

        for room in lights:

            if room.lower() in command:

                if "on" in command:
                    lights[room] = True
                    reply = room + " demo light is ON!"

                elif "off" in command:
                    lights[room] = False
                    reply = room + " demo light is OFF!"

                else:
                    reply = "Would you like " + room + " on or off?"

                break

    if "status" in command:
        total = sum(lights.values())
        reply = f"{total} out of {len(lights)} demo lights are ON."

    return {
        "reply": reply,
        "lights": lights
    }
