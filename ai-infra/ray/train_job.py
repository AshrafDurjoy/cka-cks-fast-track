"""Ray Train: the same tiny regression as ai-infra/training/ddp_train.py, but Ray starts the
workers, sets up DDP and stores checkpoints. Status: not run (ray and torch not installed here).
API names are from memory, not checked against the Ray 2.40 docs.
"""

import os
import tempfile

import torch
import ray.train
import ray.train.torch
from ray.train import Checkpoint, RunConfig, ScalingConfig
from ray.train.torch import TorchTrainer


def train_loop(config):
    model = ray.train.torch.prepare_model(  # wraps in DDP, moves to the right device
        torch.nn.Sequential(torch.nn.Linear(32, 64), torch.nn.ReLU(), torch.nn.Linear(64, 1)))
    opt = torch.optim.SGD(model.parameters(), lr=config["lr"])
    start = 0
    ckpt = ray.train.get_checkpoint()
    if ckpt:
        with ckpt.as_directory() as d:
            state = torch.load(os.path.join(d, "model.pt"))
            model.module.load_state_dict(state["model"])
            start = state["epoch"] + 1
    for epoch in range(start, config["epochs"]):
        for _ in range(20):
            x = torch.randn(64, 32)
            loss = torch.nn.functional.mse_loss(model(x), x.sum(dim=1, keepdim=True))
            opt.zero_grad()
            loss.backward()
            opt.step()
        with tempfile.TemporaryDirectory() as d:
            checkpoint = None
            if ray.train.get_context().get_world_rank() == 0:
                torch.save({"model": model.module.state_dict(), "epoch": epoch}, os.path.join(d, "model.pt"))
                checkpoint = Checkpoint.from_directory(d)
            ray.train.report({"epoch": epoch, "loss": loss.item()}, checkpoint=checkpoint)


if __name__ == "__main__":
    trainer = TorchTrainer(
        train_loop,
        train_loop_config={"lr": 0.05, "epochs": 5},
        scaling_config=ScalingConfig(num_workers=2, use_gpu=False),  # use_gpu=True on the paid path
        run_config=RunConfig(name="linear", storage_path="/tmp/ray-results"),
    )
    result = trainer.fit()
    print("final metrics:", result.metrics)
