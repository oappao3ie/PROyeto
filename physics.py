from vector import Vector3
from renderer import Sphere

class PhysicsEngine():
    def __init__(self, balls=[]):
        self.balls = balls
        self.gravity = Vector3(0, -9.81, 0)
        self.dt = 1 / 120

    def integrate(self, ball):
        
        ball.position += ball.velocity * self.dt

    def applyForces(self, ball):
        ball.velocity *= 0.99
        ball.velocity += self.gravity

    def resolveCollision(self):
        pass

    def simulate(self):
        for ball in self.balls:
            self.applyForces(ball)

            self.integrate(ball)