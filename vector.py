from math import *

def clamp(val, lo=0.0, hi=1.0):
    return max(lo, min(hi, val))


def lerp_scalar(a, b, t):
    return a + (b - a) * t


def srgb_to_linear(c):
    # Assumes normalized channels in [0.0, 1.0]
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def linear_to_srgb(c):
    return c * 12.92 if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055


class Vector3:
    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)

    def __add__(self, other):
        return Vector3(self.x + other.x, self.y + other.y, self.z + other.z)

    def __radd__(self, other):
        return self + other

    def __sub__(self, other):
        return Vector3(self.x - other.x, self.y - other.y, self.z - other.z)

    def __rsub__(self, other):
        return self - other

    def __mul__(self, other):
        b = other
        if type(other) == type(1) or type(other) == type(0.5):
            b = Vector3(other, other, other)

        return Vector3(self.x * b.x, self.y * b.y, self.z * b.z)

    def __rmul__(self, other):
        return self * other

    def __truediv__(self, other):
        b = other
        if type(other) == type(1) or type(other) == type(0.5):
            b = Vector3(other, other, other)

        return Vector3(self.x / b.x, self.y / b.y, self.z / b.z)

    def length(self):
        return sqrt(self.x**2 + self.y**2 + self.z**2)

    def normalize(self):
        return self / self.length()

    def dot(self, other):
        return (self.x * other.x) + (self.y * other.y) + (self.z * other.z)

    def lerp(self, other, w, linear_color=True):
        if not isinstance(other, Vector3):
            raise TypeError(f"Expected Vector3, got {type(other).__name__}")

        t = clamp(float(w), 0.0, 1.0)

        ax, ay, az = self.x, self.y, self.z
        bx, by, bz = other.x, other.y, other.z

        if linear_color:
            ax, ay, az = srgb_to_linear(ax), srgb_to_linear(ay), srgb_to_linear(az)
            bx, by, bz = srgb_to_linear(bx), srgb_to_linear(by), srgb_to_linear(bz)

        rx = lerp_scalar(ax, bx, t)
        ry = lerp_scalar(ay, by, t)
        rz = lerp_scalar(az, bz, t)

        if linear_color:
            rx, ry, rz = linear_to_srgb(rx), linear_to_srgb(ry), linear_to_srgb(rz)

        return Vector3(rx, ry, rz)