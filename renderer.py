import pygame as pg
import numpy as np
from numba import njit, prange
from vector import Vector3
from math import cos, sin, sqrt, floor

resolution = 2

SKY_HIT = -1
FLOOR_HIT = -2
FLOOR_Y = -4.0
TILE_SIZE = 15.0

class Sphere:
    def __init__(self, position=Vector3(0, 0, 0), radius=2, color=(128, 128, 128)):
        self.position = position
        self.radius = radius
        self.color = Vector3(color[0], color[1], color[2])
        self.velocity = Vector3(0, 0, 0)
        self.reflectiveness = 0

class Camera:
    def __init__(self):
        self.position = Vector3(0, 0, -5)
        self.pitch = 0.0
        self.yaw = 0.0
        self.LookVector = Vector3(0, 0, 0)
        self.RightVector = Vector3(0, 0, 0)


@njit(fastmath=True)
def normalize3(x, y, z):
    inv_len = 1.0 / sqrt(x * x + y * y + z * z)
    return x * inv_len, y * inv_len, z * inv_len


@njit(fastmath=True)
def get_camera_ray(ndc_x, ndc_y, cos_p, sin_p, cos_y, sin_y):
    # Apply pitch (X-axis), then yaw (Y-axis)
    pitched_y = ndc_y * cos_p - 1.0 * sin_p
    pitched_z = ndc_y * sin_p + 1.0 * cos_p

    ray_x = ndc_x * cos_y + pitched_z * sin_y
    ray_y = pitched_y
    ray_z = -ndc_x * sin_y + pitched_z * cos_y

    return normalize3(ray_x, ray_y, ray_z)


@njit(fastmath=True)
def intersect_sphere_fast(orig_x, orig_y, orig_z, dir_x, dir_y, dir_z, center_x, center_y, center_z, radius_sq):
    to_center_x = orig_x - center_x
    to_center_y = orig_y - center_y
    to_center_z = orig_z - center_z

    b = 2.0 * (to_center_x * dir_x + to_center_y * dir_y + to_center_z * dir_z)
    c = (to_center_x * to_center_x + to_center_y * to_center_y + to_center_z * to_center_z) - radius_sq
    discriminant = b * b - 4.0 * c

    if discriminant < 0.0:
        return -1.0

    sqrt_disc = sqrt(discriminant)
    t = (-b - sqrt_disc) * 0.5
    if t >= 0.0:
        return t

    t = (-b + sqrt_disc) * 0.5
    return t if t >= 0.0 else -1.0


@njit(fastmath=True)
def trace_closest_hit(orig_x, orig_y, orig_z, dir_x, dir_y, dir_z, centers, radii_sq):
    closest_t = 1e30
    hit_idx = SKY_HIT

    for i in range(len(radii_sq)):
        t = intersect_sphere_fast(
            orig_x, orig_y, orig_z,
            dir_x, dir_y, dir_z,
            centers[i, 0], centers[i, 1], centers[i, 2],
            radii_sq[i],
        )
        if 0.0 <= t < closest_t:
            closest_t = t
            hit_idx = i

    if abs(dir_y) > 1e-4:
        t_floor = (FLOOR_Y - orig_y) / dir_y
        if 0.0 < t_floor < closest_t:
            closest_t = t_floor
            hit_idx = FLOOR_HIT

    return closest_t, hit_idx


@njit(fastmath=True)
def is_in_shadow(hit_x, hit_y, hit_z, norm_x, norm_y, norm_z, sun_x, sun_y, sun_z, centers, radii_sq, ignore_idx):
    shadow_orig_x = hit_x + norm_x * 0.001
    shadow_orig_y = hit_y + norm_y * 0.001
    shadow_orig_z = hit_z + norm_z * 0.001

    for i in range(len(radii_sq)):
        if i == ignore_idx:
            continue
        t = intersect_sphere_fast(
            shadow_orig_x, shadow_orig_y, shadow_orig_z,
            sun_x, sun_y, sun_z,
            centers[i, 0], centers[i, 1], centers[i, 2],
            radii_sq[i],
        )
        if t >= 0.0:
            return True

    return False

@njit(parallel=True, fastmath=True)
def _render_kernel(
    width, height,
    aspect_ratio,
    cam_x, cam_y, cam_z,
    cos_p, sin_p, cos_y, sin_y,
    centers, radii_sq, colors, reflectiveness,
    sun_x, sun_y, sun_z,
    out_pixels,
):
    inv_w = 2.0 / width
    inv_h = 2.0 / height

    for x in prange(width):
        ndc_x = ((x + 0.5) * inv_w - 1.0) * aspect_ratio
        for y in range(height):
            ndc_y = 1.0 - (y + 0.5) * inv_h

            ray_x, ray_y, ray_z = get_camera_ray(ndc_x, ndc_y, cos_p, sin_p, cos_y, sin_y)
            closest_t, hit_idx = trace_closest_hit(cam_x, cam_y, cam_z, ray_x, ray_y, ray_z, centers, radii_sq)

            if hit_idx == SKY_HIT:
                out_pixels[x, y, 0] = 135
                out_pixels[x, y, 1] = 206
                out_pixels[x, y, 2] = 235
                continue

            hit_x = cam_x + ray_x * closest_t
            hit_y = cam_y + ray_y * closest_t
            hit_z = cam_z + ray_z * closest_t
            baseReflectiveness = 0

            if hit_idx == FLOOR_HIT:
                norm_x, norm_y, norm_z = 0.0, (1.0 if ray_y < 0.0 else -1.0), 0.0
                if (int(floor(hit_x / TILE_SIZE)) + int(floor(hit_z / TILE_SIZE))) % 2 == 0:
                    base_r, base_g, base_b = 20.0, 180.0, 60.0
                else:
                    base_r, base_g, base_b = 1.0, 90.0, 12.0
                baseReflectiveness = 0
            else:
                norm_x, norm_y, norm_z = normalize3(
                    hit_x - centers[hit_idx, 0],
                    hit_y - centers[hit_idx, 1],
                    hit_z - centers[hit_idx, 2],
                )
                base_r = colors[hit_idx, 0]
                base_g = colors[hit_idx, 1]
                base_b = colors[hit_idx, 2]
                baseReflectiveness = reflectiveness[hit_idx]

            if is_in_shadow(hit_x, hit_y, hit_z, norm_x, norm_y, norm_z, sun_x, sun_y, sun_z, centers, radii_sq, hit_idx):
                shade = 0.2
            else:
                dot = norm_x * sun_x + norm_y * sun_y + norm_z * sun_z
                shade = min(max(dot, 0.2), 1.0)

            base_r *= shade
            base_g *= shade
            base_b *= shade

            if baseReflectiveness != 0:

                refDot = norm_x * ray_x + norm_y * ray_y + norm_z * ray_z

                refX = (2 * refDot * norm_x - ray_x) * -1
                refY = (2 * refDot * norm_y - ray_y) * -1
                refZ = (2 * refDot * norm_z - ray_z) * -1

                refOriginX = hit_x + norm_x * 0.001
                refOriginY = hit_y + norm_y * 0.001
                refOriginZ = hit_z + norm_z * 0.001

                Rclosest_t, Rhit_idx = trace_closest_hit(refOriginX, refOriginY, refOriginZ, refX, refY, refZ, centers, radii_sq)

                rHitX = hit_x + refX * Rclosest_t
                rHitY = hit_y + refY * Rclosest_t
                rHitZ = hit_z + refZ * Rclosest_t

                Rnorm_x, Rnorm_y, Rnorm_z = 0, 0, 0

                reflectedR = 0
                reflectedG = 0
                reflectedB = 0

                if Rhit_idx == SKY_HIT:
                    reflectedR = 135
                    reflectedG = 206
                    reflectedB = 235
                elif Rhit_idx == FLOOR_HIT:
                    Rnorm_x, Rnorm_y, Rnorm_z = 0.0, (1.0 if refY < 0.0 else -1.0), 0.0
                    if (int(floor(rHitX / TILE_SIZE)) + int(floor(rHitZ / TILE_SIZE))) % 2 == 0:
                        reflectedR, reflectedG, reflectedB = 20.0, 180.0, 60.0
                    else:
                        reflectedR, reflectedG, reflectedB = 1.0, 90.0, 12.0
                else:
                    Rnorm_x, Rnorm_y, Rnorm_z = normalize3(
                        rHitX - centers[Rhit_idx, 0],
                        rHitY - centers[Rhit_idx, 1],
                        rHitZ - centers[Rhit_idx, 2],
                    )
                    reflectedR = colors[Rhit_idx, 0]
                    reflectedG = colors[Rhit_idx, 1]
                    reflectedB = colors[Rhit_idx, 2]

                Rshade = 1.0
                if is_in_shadow(rHitX, rHitY, rHitZ, Rnorm_x, Rnorm_y, Rnorm_z, sun_x, sun_y, sun_z, centers, radii_sq, Rhit_idx):
                    Rshade = 0.2
                elif Rhit_idx != SKY_HIT:
                    dot = Rnorm_x * sun_x + Rnorm_y * sun_y + Rnorm_z * sun_z
                    Rshade = min(max(dot, 0.2), 1.0)

                reflectedR *= Rshade
                reflectedG *= Rshade
                reflectedB *= Rshade

                base_r = base_r + baseReflectiveness * (reflectedR - base_r)
                base_g = base_g + baseReflectiveness * (reflectedG - base_g)
                base_b = base_b + baseReflectiveness * (reflectedB - base_b)

                
            base_r = min(base_r, 255)
            base_g = min(base_g, 255)
            base_b = min(base_b, 255)

            out_pixels[x, y, 0] = int(base_r)
            out_pixels[x, y, 1] = int(base_g)
            out_pixels[x, y, 2] = int(base_b)


class Renderer:
    def __init__(self, windowSize=(500, 500), windowSurface=None):
        self.viewportWidth = windowSize[0]
        self.viewportHeight = windowSize[1]
        self.surface = windowSurface
        self.camera = Camera()
        self.scene = []

        self.width = self.viewportWidth // resolution
        self.height = self.viewportHeight // resolution
        self.aspect_ratio = self.viewportWidth / self.viewportHeight
        self.buffer = pg.Surface((self.width, self.height))
        self.pixel_array = np.zeros((self.width, self.height, 3), dtype=np.uint8)
        self.sun_dir = Vector3(0, 0.5, -0.5).normalize()

    def drawFrame(self, time=0):
        cos_p, sin_p = cos(self.camera.pitch), sin(self.camera.pitch)
        cos_y, sin_y = cos(self.camera.yaw), sin(self.camera.yaw)

        self.camera.LookVector = Vector3(cos_p * sin_y, -sin_p, cos_p * cos_y)
        self.camera.RightVector = Vector3(cos_y, 0, -sin_y)

        n = len(self.scene)
        centers = np.empty((n, 3), dtype=np.float64)
        radii_sq = np.empty(n, dtype=np.float64)
        colors = np.empty((n, 3), dtype=np.float64)
        reflectiveness = np.empty(n, dtype=np.float64)

        for i, ball in enumerate(self.scene):
            centers[i, 0] = ball.position.x
            centers[i, 1] = ball.position.y
            centers[i, 2] = ball.position.z
            radii_sq[i] = ball.radius * ball.radius
            colors[i, 0] = ball.color.x
            colors[i, 1] = ball.color.y
            colors[i, 2] = ball.color.z
            reflectiveness[i] = ball.reflectiveness

        _render_kernel(
            self.width, self.height,
            self.aspect_ratio,
            self.camera.position.x, self.camera.position.y, self.camera.position.z,
            cos_p, sin_p, cos_y, sin_y,
            centers, radii_sq, colors, reflectiveness,
            self.sun_dir.x, self.sun_dir.y, self.sun_dir.z,
            self.pixel_array,
        )

        pg.surfarray.blit_array(self.buffer, self.pixel_array)
        pg.transform.scale(self.buffer, (self.viewportWidth, self.viewportHeight), self.surface)