import pygame as pg
from renderer import*
from vector import Vector3
from math import *
from random import randint
from physics import PhysicsEngine

mw = pg.display.set_mode((500, 500))
clock = pg.time.Clock()
fps = 60
pg.event.set_grab(True)
pg.mouse.set_visible(False)
mainRenderer = Renderer((500, 500), mw)
engine = PhysicsEngine()

lastMouseX = -1
lastMouseY = -1

Wholding = False
Sholding = False
Aholding = False
Dholding = False

def sign(x):
    if x < 0:
        return -1
    else:
        return 1

def spawnBalls():
    for i in range(100):
        ball = Sphere(Vector3(randint(-1, 1), randint(0, 10), randint(-1, 1)), randint(1, 3))
        ball.reflectiveness = randint(0, 10)/10
        mainRenderer.scene.append(ball)

spawnBalls()

while True:
    mw.fill((255, 255, 255))

    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            exit(0)
        if event.type == pg.MOUSEMOTION:
            diffX, diffY = event.rel
            mainRenderer.camera.yaw += radians(diffX)
            limit = radians(86)
            if abs(mainRenderer.camera.pitch) <= limit:
                mainRenderer.camera.pitch += radians(diffY)

            mainRenderer.camera.pitch = max(-limit, min(limit, mainRenderer.camera.pitch))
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

    engine.balls = mainRenderer.scene

    engine.simulate()

    mainRenderer.drawFrame(clock.get_time())
    clock.tick(fps)
    pg.display.update()