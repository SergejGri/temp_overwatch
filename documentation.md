# Documentation

How temp_overwatch works, why it is built this way, and how to fix problems.
For installation, see the [README](README.md).

## How it works

1. A browser opens `http://<server-ip>:8090`.
2. `main.py` reads the CPU and SSD temperature.
3. It puts both values into the HTML page and sends it back.
4. After 5 seconds the browser reloads the page, and it starts again.

Nothing is stored. The page always shows the current values.

## Where the temperatures come from

Linux provides sensor values as small text files in `/sys/class/hwmon`. Each
chip has its own folder:

| File | Content | Example |
|---|---|---|
| `name` | Name of the chip | `coretemp` |
| `temp1_input` | Temperature in thousandths of a degree | `47000` = 47 °C |

Two chips are used:

| Chip | Device |
|---|---|
| `coretemp` | CPU |
| `nvme` | SSD |

Both sensors work in whole degrees, so the page shows no decimals.

## The code

| Part of `main.py` | Job |
|---|---|
| `PAGE` | The HTML page with placeholders for the two values |
| `find_chip()` | Finds the folder of a chip by its name |
| `read_temperature()` | Reads `temp1_input` and converts it to °C |
| `Dashboard` | Answers each browser request with the finished page |
| `main()` | Starts the web server on port 8090 |

CSS in `PAGE` needs double braces `{{ }}`. Single braces are placeholders.

## Why it is built this way

**Why search for the chip by name?**
The folder numbers (`hwmon1`, `hwmon2`) can change after a reboot. A fixed path
could show the SSD temperature as the CPU temperature without any error.

**Why no Flask?**
It would save only a few lines, but would need extra packages on the server.

**Why does it not run as root?**
Reading the sensors needs no special rights. With `DynamicUser=yes`, systemd
runs the script as a temporary user with very limited access.

**Why is it in `/opt` and not in `/root`?**
The temporary user cannot read `/root`.

## Useful commands

Run these on the server.

| Task | Command |
|---|---|
| Check the state | `systemctl status temp-overwatch` |
| Restart | `systemctl restart temp-overwatch` |
| Stop until the next boot | `systemctl stop temp-overwatch` |
| Stop and do not start at boot | `systemctl disable --now temp-overwatch` |
| Show the log | `journalctl -u temp-overwatch -n 30` |

After changing the service file, run `systemctl daemon-reload` and then restart.

## Troubleshooting

| Problem | Solution |
|---|---|
| Page does not load | Check the state. If it is running, check whether a firewall blocks port 8090 |
| Log says `No hwmon chip found` | Run `grep . /sys/class/hwmon/hwmon*/name` and compare the names with those in `main.py` |
| Log says `Address already in use` | Another program uses port 8090, maybe a copy of the script started by hand. Find it with `ss -ltnp \| grep 8090` |
| A change is not visible | Copy `main.py` to `/opt/temp_overwatch/` and restart the service |

## Common changes

**Show another sensor:** look up its name with the `grep` command above, add a
`find_chip()` line, a line in `PAGE`, and the value in `PAGE.format(...)`.

**Use another port:** change `8090` in `main()` (it appears twice) and restart
the service.

**Change the reload time:** edit `content="5"` in `PAGE`. The value is in
seconds.
