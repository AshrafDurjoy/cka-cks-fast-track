"""Ray Serve app: a tiny "model" (a linear function) behind HTTP, with autoscaling set in
rayservice.yaml. Status: not run (ray not installed here).

  curl -X POST http://localhost:8000/ -d '{"x": [1, 2, 3]}'   ->   {"y": [3.0, 5.0, 7.0]}
"""

from ray import serve
from starlette.requests import Request


@serve.deployment
class Linear:
    def __init__(self, a: float = 2.0, b: float = 1.0):
        self.a, self.b = a, b  # stands in for loading weights once per replica

    async def __call__(self, request: Request):
        body = await request.json()
        return {"y": [self.a * v + self.b for v in body.get("x", [])]}


app = Linear.bind()
