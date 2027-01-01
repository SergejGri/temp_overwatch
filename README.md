# temp_overwatch

A small web page that shows the CPU and SSD temperature of a Proxmox server.
Open it from any device in your home network.

The whole dashboard is one Python file and uses only the standard library, so
there is nothing extra to install on the server.

## Requirements

- Proxmox or another Linux system with systemd and Python3
- An Intel CPU (`coretemp`) and an NVMe SSD (`nvme`)
- SSH access to the server as root

Check that both sensors exist. Run this on the server:

```bash
grep . /sys/class/hwmon/hwmon*/name
```

The list should contain `coretemp` and `nvme`.

## Install

Run these commands on your PC, in this folder. Replace `<server-ip>` with the
address of your server.

```bash
ssh root@<server-ip> mkdir -p /opt/temp_overwatch
scp main.py root@<server-ip>:/opt/temp_overwatch/
scp temp-overwatch.service root@<server-ip>:/etc/systemd/system/
ssh root@<server-ip> "systemctl daemon-reload && systemctl enable --now temp-overwatch"
```

Then open `http://<server-ip>:8090`.

The dashboard now runs in the background and starts again after a reboot.

## Update

After changing `main.py`:

```bash
scp main.py root@<server-ip>:/opt/temp_overwatch/
ssh root@<server-ip> systemctl restart temp-overwatch
```

## Security

The page has no login. Everyone in your network can open it. Do not forward
port 8090 to the internet.

## More

[documentation.md](documentation.md) explains how it works and what to do when
something breaks.
