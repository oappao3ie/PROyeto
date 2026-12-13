import pygame as pg
from vector import Vector3
from math import*

resolution  = 8

class Sphere():
    def __init__(self, position=Vector3(0, 0, 0), radius = 2, color=(128, 128, 128)):

        self.position = position
        self.radius = radius
        self.color = Vector3(color[0], color[1], color[2])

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

class Camera():
    def __init__(self):
        self.position = Vector3(0, 0, -5)
        self.pitch = 0
        self.yaw = 0
        self.LookVector = Vector3(0, 0, 0)
        self.RightVector = Vector3(0, 0, 0)

class Renderer():
    def __init__(self, windowSize=(500, 500), windowSurface=None):

        self.viewportWidth = windowSize[0]
        self.viewportHeight = windowSize[1]
        self.surface = windowSurface
        self.camera = Camera()

    def drawFrame(self, time=0):
        aspect_ratio = self.viewportWidth / self.viewportHeight

        width = self.viewportWidth // resolution
        height = self.viewportHeight // resolution

        buffer = pg.surface.Surface((width, height))

        ray_origin = self.camera.position

        inv_w = 2.0 / width
        inv_h = 2.0 / height

        # Precompute trig values for camera rotation (in radians)
        cos_p, sin_p = cos(self.camera.pitch), sin(self.camera.pitch)
        cos_y, sin_y = cos(self.camera.yaw), sin(self.camera.yaw)

        balls = [Sphere(Vector3(0, 1, 0), 2, (255, 0, 0)), Sphere(Vector3(0, -2, 0), 3.5, (0, 255, 0)), Sphere(Vector3(3, 4, -3), 2, (0, 0, 255))]

        self.camera.LookVector = Vector3(
            cos_p * sin_y,
            -sin_p,
            cos_p * cos_y
        )

        self.camera.RightVector = Vector3(
            cos_y,
            0,
            -sin_y
        )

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

                closestT = float(inf)
                closestData = None
                
                for ball in balls:
                    hit = intersect_sphere(ray_origin, ray_dir, ball.position, ball.radius)
                    
                    if hit is not None and hit[0] < closestT:
                        closestT = hit[0]
                        closestData = (hit[0], hit[1], hit[2], ball)

                if closestData is not None:

                    t, hit_point, normal, hitBall = closestData
                        
                    baseColor = hitBall.color
                    sunDir = Vector3(0, 1, -0.5)
    
                    dot = normal.dot(sunDir)
    
                    dot = min(max(dot, 0.2), 1)
    
                    vColor = baseColor * dot
                    color = (vColor.x, vColor.y, vColor.z)

                    for ball in balls:
                        if ball is hitBall:
                            continue
                        hit = intersect_sphere(hit_point + (normal * 0.001), sunDir, ball.position, ball.radius)

                        if hit:
                            vColor = baseColor * 0.2
                            color = (vColor.x, vColor.y, vColor.z)
                            break
    
                    buffer.set_at((x, y), color)
                    continue

                else:
                    buffer.set_at((x, y), (135, 206, 235))
                    continue

        buffer.unlock()
        pg.transform.scale(buffer, (self.viewportWidth, self.viewportHeight), self.surface)


                