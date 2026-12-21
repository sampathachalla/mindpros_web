"""Pulses on the module pathways, used from Scene 02 Step 03 on. Pathways carry one pulse at a time."""
import bpy

from mp_build import Surface, animate, curves_of

HEAD, DIRECTION, GAIN = '["pulse_head"]', '["pulse_direction"]', '["pulse_gain"]'
TAIL = 2.5  # distance a pulse runs past the end so its tail leaves too


def scale_emission(material, factor):
    """Multiply a material's glow. factor receives the Surface and returns a socket that is 1 by default."""
    surface = Surface.__new__(Surface)
    surface.mat = bpy.data.materials[material]
    surface._bind()
    strength = surface.shader.inputs["Emission Strength"]
    surface.links.new(surface.math("MULTIPLY", strength.links[0].from_socket, factor(surface)), strength)


def finish_pulse(name, end):
    """Let a pulse that was still travelling finish at the speed it already has."""
    path = bpy.data.objects[f"PATHWAY_{name}"]
    a, b = curves_of(path, HEAD)[0].keyframe_points[-2:]
    animate(path, HEAD, {end: b.co.y + (b.co.y - a.co.y) / (b.co.x - a.co.x) * (end - b.co.x)}, "LINEAR")


def send(name, direction, start, end, gain, step_end):
    """One signal along a pathway. direction is 1 away from the processor and -1 toward it.

    Returns the frame it touches the chip.
    """
    path = bpy.data.objects[f"PATHWAY_{name}"]
    length, resting = path["path_length"], curves_of(path, HEAD)[0].keyframe_points[-1]
    first, last = (-0.1, length + TAIL) if direction == 1 else (length + 0.1, -TAIL)
    speed, stop = (last - first) / (end - start), min(end, step_end)
    keys = {start: first, stop: first + speed * (stop - start)}
    if round(resting.co.x) < start - 1:
        keys = {start - 1: resting.co.y, **keys}
    animate(path, HEAD, keys, "LINEAR")
    # Hold the finished pulse, then jump to the new start while it is dark.
    next(k for k in curves_of(path, HEAD)[0].keyframe_points if round(k.co.x) == start - 1).interpolation = "CONSTANT"
    animate(path, DIRECTION, {start: float(direction)}, "CONSTANT")
    animate(path, GAIN, {start: gain}, "CONSTANT")
    return start if direction == -1 else start + (length - first) / speed
