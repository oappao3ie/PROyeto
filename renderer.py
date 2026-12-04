import pygame as pg
from vector import Vector3
from math import*

resolution  = 4

def intersect_sphere(
    ray_origin: Vector3,
    ray_dir: Vector3,
    sphere_center: Vector3,
    sphere_radius: float,
):
    """Returns (t, hit_point, normal) for the closest intersection, or None if missed."""
    # Ensure ray_dir is normalized (returns a new Vector3 without mutating the original)
    d = ray_dir.normalize()

    # Vector from sphere center to ray origin
    v = ray_origin - sphere_center

    # Quadratic coefficients (a = 1 since d is normalized)
    b = 2.0 * v.dot(d)
    c = v.dot(v) - sphere_radius**2

    # Discriminant
    discriminant = b**2 - 4.0 * c

    if discriminant < 0:
        return None  # Ray misses the sphere

    sqrt_disc = sqrt(discriminant)

    # Check the nearer intersection first
    t1 = (-b - sqrt_disc) / 2.0
    if t1 >= 0:
        hit_point = ray_origin + d * t1
        normal = (hit_point - sphere_center).normalize()
        return t1, hit_point, normal

    # If t1 < 0, the ray starts inside the sphere; check the exit point t2
    t2 = (-b + sqrt_disc) / 2.0
    if t2 >= 0:
        hit_point = ray_origin + d * t2
        normal = (hit_point - sphere_center).normalize()
        return t2, hit_point, normal

    return False, False, False

class Renderer():
    def __init__(self, windowSize=(500, 500), windowSurface=None):

        self.viewportWidth = windowSize[0]
        self.viewportHeight = windowSize[1]
        self.surface = windowSurface
        self.cameraOrigin = Vector3(0, 0, -5)

    def drawFrame(self, time=0):
        aspect_ratio = self.viewportWidth / self.viewportHeight

        width = self.viewportWidth // resolution
        height = self.viewportHeight // resolution

        buffer = pg.surface.Surface((width, height))

        # 2. Precompute invariants outside the loops
        ray_origin = self.cameraOrigin
        sphere_center = Vector3(0.0, 0.0, 0.0)
        radius_sq = 1.5 * 1.5

        # Vector from sphere center to ray origin (constant for a fixed camera)
        v = ray_origin - sphere_center
        c_val = v.dot(v) - radius_sq

        inv_w = 2.0 / width
        inv_h = 2.0 / height

        # Lock surface for fast direct pixel writes
        buffer.lock()
        for x in range(width):
            ndc_x = ((x + 0.5) * inv_w - 1.0) * aspect_ratio
            for y in range(height):
                ndc_y = 1.0 - (y + 0.5) * inv_h

                # Inline math avoids function call & Vector3 object overhead
                # Normalize direction manually
                length = sqrt(ndc_x * ndc_x + ndc_y * ndc_y + 1.0)
                dx = ndc_x / length
                dy = ndc_y / length
                dz = 1.0 / length

                b = 2.0 * (v.x * dx + v.y * dy + v.z * dz)
                discriminant = b * b - 4.0 * c_val

                if discriminant >= 0.0:
                    buffer.set_at((x, y), (255, 255, 255))
                else:
                    buffer.set_at((x, y), (0, 0, 0))
        buffer.unlock()

        pg.transform.scale(buffer, (self.viewportWidth, self.viewportHeight), self.surface)


                