import pygame as pg
import renderer
from vector import Vector3

mw = pg.display.set_mode((500, 500))
clock = pg.time.Clock()
fps = 60
mainRenderer = renderer.Renderer((500, 500), mw)

while True:
    mw.fill((255, 255, 255))

    mainRenderer.drawFrame(clock.get_time())

    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            exit(0)
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_w:
                mainRenderer.cameraOrigin -= Vector3(0, 0, -0.25)

    clock.tick(fps)
    pg.display.update()