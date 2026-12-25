# light_group

Lights of several devices as one, set up on the devices themselves: no YAML, no Home Assistant, no automation.
Every light of this project has it (`lib/light/shared/group.yaml`).

## How a group comes about

| "Light Group" on the device | Device name (friendly name) | Group | Member |
| --- | --- | --- | --- |
| `Living Room Light Bar 1` | anything | Living Room Light Bar | 1, shows the light of the group |
| `Living Room Light Bar 2` | anything | Living Room Light Bar | 2 |
| `Living Room` | anything | Living Room | without a number |
| empty | `Living Room Light Bar 1` | Living Room Light Bar | 1, shows the light of the group |
| empty | `Living Room Light Bar` | none | |

A number is 1 to 99 after a space, without a leading zero: the six characters a name gets from the MAC address
(`Light Bar 4f12a9`, `... 123456`) never make a group, so two devices of the same product don't group by
themselves.

## What the group does

- **Member 1** shows one more light, named after the group ("Living Room Light Bar"). What it is set to (on, off,
  brightness, colour, white tone) goes to every member and to its own light. The members show it as far as their
  light can: a white light takes only the brightness of a colour, a light without a white tone keeps its own.
  A running effect stops.
- **Every member** keeps its own light, which stays a light of its own: switching it switches nothing else.
- Member 1 lists who is there under "Light Group Members" (every member says hello once a minute, a member not
  heard for three minutes drops out).
- Changing the group takes effect at once. When it changes whether a device is member 1, or the name of the group
  of member 1, the device restarts once: Home Assistant reads the entities and their names at the start.

## The network

UDP broadcast to port 18522 (`light_group_port`) of the local network, the same port on every device. A packet
carries the group name, a sender ID (from the MAC address) and a counter: packets of other groups, own packets,
duplicates and packets of another protocol are dropped (`group_protocol.cpp`, tested on the host by
`tests/test_light_group.py`). UDP may lose a packet, so every change is sent a second time 150 ms later; a member that
got the first one takes the second for the duplicate it is. A sender that starts again counts from the beginning: after
a pause its packets are taken as new, whatever their counter says. The light of the group sends nothing for the first 5 s after a start, so a restart of
member 1 switches no other device.

Two devices with number 1 both show the light of the group and follow each other without sending again.
