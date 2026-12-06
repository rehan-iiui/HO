
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os

# ==================================
# ROBOHOME PYTHON BACKEND
# ==================================

PORT = int(os.environ.get("PORT", 8000))

lights = {
    "Bedroom": False,
    "Living Room": False,
    "Kitchen": False,
    "Hallway": False
}


class RoboHomeServer(BaseHTTPRequestHandler):

    def send_json(self, data):

        response = json.dumps(data).encode("utf-8")

        self.send_response(200)
        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )
        self.send_header(
            "Content-Length",
            str(len(response))
        )
        self.send_header(
            "Access-Control-Allow-Origin",
            "*"
        )
        self.end_headers()

        self.wfile.write(response)

    def do_GET(self):

        if self.path == "/api/status":

            self.send_json({
                "lights": lights
            })

        else:

            try:
                with open("index.html", "rb") as file:
                    page = file.read()

                self.send_response(200)
                self.send_header(
                    "Content-Type",
                    "text/html; charset=utf-8"
                )
                self.send_header(
                    "Content-Length",
                    str(len(page))
                )
                self.end_headers()

                self.wfile.write(page)

            except FileNotFoundError:

                self.send_error(
                    404,
                    "Please put index.html beside app.py"
                )

    def do_POST(self):

        if self.path != "/api/command":
            self.send_error(404)
            return

        length = int(
            self.headers.get("Content-Length", 0)
        )

        body = self.rfile.read(length)

        try:
            data = json.loads(body.decode("utf-8"))
            command = data.get("command", "").lower().strip()

        except (json.JSONDecodeError, UnicodeDecodeError):
            self.send_json({
                "reply": "I couldn't understand that request.",
                "lights": lights
            })
            return

        reply = self.process_command(command)

        self.send_json({
            "reply": reply,
            "lights": lights
        })

    def process_command(self, command):

        # GREETINGS

        if any(word in command for word in [
            "hello", "hi", "hey"
        ]):
            return "Hello! I'm Robo. How can I help?"

        # PERSONALITY

        if "how are you" in command:
            return "I'm doing great! Ready to help."

        if "your name" in command:
            return "I'm Robo, your home assistant."

        if "thank" in command:
            return "You're welcome!"

        # ALL LIGHTS

        if "all" in command and "light" in command:

            if "on" in command:
                for room in lights:
                    lights[room] = True

                return "All demo lights are now ON!"

            if "off" in command:
                for room in lights:
                    lights[room] = False

                return "All demo lights are now OFF!"

        # INDIVIDUAL ROOM LIGHTS

        for room in lights:

            if room.lower() in command:

                if "on" in command:
                    lights[room] = True
                    return room + " demo light is ON!"

                if "off" in command:
                    lights[room] = False
                    return room + " demo light is OFF!"

                return "Would you like to turn " + room + " on or off?"

        # STATUS

        if "status" in command:

            total = sum(lights.values())

            return (
                str(total)
                + " out of "
                + str(len(lights))
                + " demo lights are ON."
            )

        return (
            "I'm still learning! Try saying "
            "'turn on bedroom' or 'turn off all lights'."
        )


# ==================================
# START SERVER
# ==================================

server = HTTPServer(
    ("127.0.0.1", PORT),
    RoboHomeServer
)

print("--------------------------------")
print("       ROBOHOME SERVER")
print("--------------------------------")
print("Python backend is running!")
print("Open this address in your browser:")
print("http://127.0.0.1:8000")
print("--------------------------------")

try:
    server.serve_forever()

except KeyboardInterrupt:
    print("RoboHome server stopped.")

finally:
    server.server_close()
