import pygame as pg
import renderer
from vector import Vector3
from math import *

mw = pg.display.set_mode((500, 500))
clock = pg.time.Clock()
fps = 60
mainRenderer = renderer.Renderer((500, 500), mw)

lastMouseX = -1
lastMouseY = -1


while True:
    mw.fill((255, 255, 255))

    mX, mY = pg.mouse.get_pos()

    if lastMouseX != -1:

        diffX = mX - 250
        diffY = mY - 250

        mainRenderer.yaw += radians(diffX)
        mainRenderer.pitch += radians(diffY)

    lastMouseX = mX
    lastMouseY = mY

    mainRenderer.drawFrame(clock.get_time())

    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            exit(0)
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_w:
                mainRenderer.cameraOrigin -= Vector3(0, 0, -0.25)
            if event.key == pg.K_ESCAPE:
                pg.quit()
                exit(0)

    pg.mouse.set_pos((250, 250))

    clock.tick(fps)
    pg.display.update()