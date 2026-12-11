import pygame as pg
from vector import Vector3
from math import*

resolution  = 8

class Sphere():
    def __init__(self, position=Vector3(0, 0, 0), radius = 2):

        self.position = position
        self.radius = radius

def intersect_sphere(
    ray_origin: Vector3,
    ray_dir: Vector3,
    sphere_center: Vector3,
    sphere_radius: float,
):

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
        return (t1, hit_point, normal)

    # If t1 < 0, the ray starts inside the sphere; check the exit point t2
    t2 = (-b + sqrt_disc) / 2.0
    if t2 >= 0:
        hit_point = ray_origin + d * t2
        normal = (hit_point - sphere_center).normalize()
        return (t2, hit_point, normal)

    return None

class Renderer():
    def __init__(self, windowSize=(500, 500), windowSurface=None):

        self.viewportWidth = windowSize[0]
        self.viewportHeight = windowSize[1]
        self.surface = windowSurface
        self.cameraOrigin = Vector3(0, 0, -5)
        self.pitch = 0
        self.yaw = 0

    def drawFrame(self, time=0):
        aspect_ratio = self.viewportWidth / self.viewportHeight

        width = self.viewportWidth // resolution
        height = self.viewportHeight // resolution

        buffer = pg.surface.Surface((width, height))

        ray_origin = self.cameraOrigin
        sphere_center = Vector3(0.0, 0.0, 0.0)
        sphere_radius = 1.5

        inv_w = 2.0 / width
        inv_h = 2.0 / height

        # Precompute trig values for camera rotation (in radians)
        cos_p, sin_p = cos(self.pitch), sin(self.pitch)
        cos_y, sin_y = cos(self.yaw), sin(self.yaw)

        buffer.lock()
        for x in range(width):
            ndc_x = ((x + 0.5) * inv_w - 1.0) * aspect_ratio
            for y in range(height):
                ndc_y = 1.0 - (y + 0.5) * inv_h

                # 1. Local ray direction (camera space)
                dx, dy, dz = ndc_x, ndc_y, 1.0

                # 2. Apply Pitch (rotate around X-axis)
                dy_p = dy * cos_p - dz * sin_p
                dz_p = dy * sin_p + dz * cos_p

                # 3. Apply Yaw (rotate around Y-axis)
                dx_final = dx * cos_y + dz_p * sin_y
                dz_final = -dx * sin_y + dz_p * cos_y

                ray_dir = Vector3(dx_final, dy_p, dz_final).normalize()

                # 4. Call the intersection function
                hit = intersect_sphere(ray_origin, ray_dir, sphere_center, sphere_radius)

                if hit is None:
                    buffer.set_at((x, y), (0, 0, 0))
                    continue

                t, hit_point, normal = hit

                baseColor = Vector3(128, 128, 128)
                sunDir = Vector3(0, 1, 0.5)

                dot = normal.dot(sunDir)

                dot = min(max(dot, 0), 1)

                vColor = baseColor * dot
                color = (vColor.x, vColor.y, vColor.z)

                buffer.set_at((x, y), color)

        buffer.unlock()
        pg.transform.scale(buffer, (self.viewportWidth, self.viewportHeight), self.surface)


                