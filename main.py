import pygame as pg
import renderer
from vector import Vector3
from math import *

mw = pg.display.set_mode((500, 500))
clock = pg.time.Clock()
fps = 60
pg.event.set_grab(True)
pg.mouse.set_visible(False)
mainRenderer = renderer.Renderer((500, 500), mw)

lastMouseX = -1
lastMouseY = -1

Wholding = False
Sholding = False
Aholding = False
Dholding = False

while True:
    mw.fill((255, 255, 255))

    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            exit(0)
        if event.type == pg.MOUSEMOTION:
            diffX, diffY = event.rel
            mainRenderer.camera.yaw += radians(diffX)
            mainRenderer.camera.pitch += radians(diffY)
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_w:
                Wholding = True
            if event.key == pg.K_s:
                Sholding = True
            if event.key == pg.K_a:
                Aholding = True
            if event.key == pg.K_d:
                Dholding = True
            if event.key == pg.K_ESCAPE:
                pg.quit()
                exit(0)
        if event.type == pg.KEYUP:
            if event.key == pg.K_w:
                Wholding = False
            if event.key == pg.K_s:
                Sholding = False
            if event.key == pg.K_a:
                Aholding = False
            if event.key == pg.K_d:
                Dholding = False

    if Wholding:
        mainRenderer.camera.position += mainRenderer.camera.LookVector*0.3
    if Sholding:
        mainRenderer.camera.position -= mainRenderer.camera.LookVector*0.3
    if Aholding:
        mainRenderer.camera.position -= mainRenderer.camera.RightVector*0.3
    if Dholding:
        mainRenderer.camera.position += mainRenderer.camera.RightVector*0.3

    mainRenderer.drawFrame(clock.get_time())
    clock.tick(fps)
    pg.display.update()