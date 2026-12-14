from vector import Vector3
from renderer import Sphere

class PhysicsEngine:
    def __init__(self, balls=None):
        self.balls = balls if balls is not None else []
        self.gravity = Vector3(0, -9.81, 0)
        self.dt = 1 / 60
        self.damping = 0.5  # velocity lost per second

    def applyForces(self, ball):
        ball.velocity += self.gravity * self.dt
        ball.velocity *= 0.99

    def integrate(self, ball):
        ball.position += ball.velocity * self.dt

    def ballCollision(self, bA, bB):
        diff = bB.position - bA.position
        dist = diff.length()
        combinedRadii = bA.radius + bB.radius

        if dist >= combinedRadii:
            return

        if dist == 0:
            collisionNormal = Vector3(0, 1, 0)
            dist = 0.0001
        else:
            collisionNormal = diff / dist

        overlap = combinedRadii - dist
        correction = collisionNormal * (overlap * 0.5)
        bA.position -= correction
        bB.position += correction

        relVel = bB.velocity - bA.velocity
        velAlongNormal = relVel.dot(collisionNormal)
        if velAlongNormal > 0:
            return

        restitution = 0.3 if abs(velAlongNormal) > 0.2 else 0.0
        j = -(1 + restitution) * velAlongNormal / 2.0

        bA.velocity -= collisionNormal * j
        bB.velocity += collisionNormal * j

    def ballFloorCollision(self, bA):
        floor_y = -4 + bA.radius
        if bA.position.y < floor_y:
            bA.position = Vector3(bA.position.x, floor_y, bA.position.z)

            if bA.velocity.y < 0:
                restitution = 0.3
                bA.velocity = Vector3(
                    bA.velocity.x,
                    -bA.velocity.y * restitution,
                    bA.velocity.z,
                )

    def resolveCollisions(self, iterations=1):
        n = len(self.balls)
        for _ in range(iterations):
            for i in range(n):
                for j in range(i + 1, n):
                    self.ballCollision(self.balls[i], self.balls[j])
            for ball in self.balls:
                self.ballFloorCollision(ball)

    def simulate(self):
        for ball in self.balls:
            self.applyForces(ball)
            self.integrate(ball)

        self.resolveCollisions()