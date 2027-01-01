"""
/sys/class/hwmon/hwmon*/name

Folder	    Chip	    What it is
hwmon2	    coretemp	CPU
hwmon1	    nvme	    SSD
hwmon0	    acpitz	    Board sensor, often imprecise or stuck at one value
hwmon3	    iwlwifi_1	Wi-Fi card. Currently not connected.
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HWMON_DIR = Path("/sys/class/hwmon")


PAGE = """
<!DOCTYPE html>
<html lang="en">

<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="refresh" content="5">

  <title>Beelink Temperatures</title>

  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 400px; margin: 40px auto; padding: 0 16px; }}
    p {{ display: flex; justify-content: space-between; font-size: 24px; }}
  </style>
</head>

<body>
  <p><span>CPU</span> <strong>{cpu_temp:.0f} °C</strong></p>
  <p><span>SSD</span> <strong>{ssd_temp:.0f} °C</strong></p>
</body>
</html>
"""




def find_chip(wanted: str) -> Path:
    """
    Return the folder of the wanted chip in /sys/class/hwmon.
    The numbers can change after a reboot, e.g. hwmon2 becomes nvme
    instead of coretemp, thus searching by name.
    """
    for chip in HWMON_DIR.glob("hwmon*"):
        if (chip / "name").read_text().strip() == wanted:
            return chip
    raise RuntimeError(f"No hwmon chip found with name: {wanted}")


def read_temperature(path_to_chip):
    temp = (path_to_chip / "temp1_input").read_text().strip()
    return float(temp) / 1000


PATH_CPU = find_chip("coretemp")
PATH_SSD = find_chip("nvme")

class Dashboard(BaseHTTPRequestHandler):
    def do_GET(self):
        html = PAGE.format(
            cpu_temp=read_temperature(PATH_CPU),
            ssd_temp=read_temperature(PATH_SSD),
        )
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode())

    def log_message(self, *args):
        pass


def main():
    print("Dashboard running on port 8090")
    ThreadingHTTPServer(("0.0.0.0", 8090), Dashboard).serve_forever()


if __name__ == "__main__":
    main()
