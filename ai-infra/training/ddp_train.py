"""Tiny PyTorch DDP training run on CPU (gloo) with manifest-last checkpoints and resume.
Launched by torchrun in each pod of job.yaml. Status: not run (torch not installed here).

  torchrun --nnodes 2 --nproc-per-node 1 --node-rank $RANK --master-addr train-0.train \
    --master-port 29500 ddp_train.py --steps 200 --ckpt /ckpt --every 50

DDP keeps the model identical on every rank, so only rank 0 saves. On resume rank 0 loads the
weights before DDP wraps the model; DDP then broadcasts rank 0's weights to the other ranks.
"""

import argparse
import io
import time

import torch
import torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP

import checkpoint as ck


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=200)
    ap.add_argument("--every", type=int, default=50)
    ap.add_argument("--ckpt", default="/ckpt")
    ap.add_argument("--slow-rank", type=int, default=-1, help="make one rank slow, for design 13 practice")
    args = ap.parse_args()

    dist.init_process_group("gloo")  # NCCL on GPUs; gloo works on CPU
    rank, world = dist.get_rank(), dist.get_world_size()
    torch.manual_seed(0)

    net = torch.nn.Sequential(torch.nn.Linear(32, 64), torch.nn.ReLU(), torch.nn.Linear(64, 1))
    start = [0]
    if rank == 0:
        latest = ck.latest_complete(args.ckpt)
        if latest is not None:
            net.load_state_dict(torch.load(io.BytesIO(ck.read(args.ckpt, latest)["model"])))
            start[0] = latest
            print(f"resumed from step {latest}", flush=True)
    dist.broadcast_object_list(start, src=0)  # every rank learns the resume step
    model = DDP(net)  # broadcasts rank 0's parameters to all ranks
    opt = torch.optim.SGD(model.parameters(), lr=0.05)  # plain SGD has no state to restore

    for step in range(start[0] + 1, args.steps + 1):
        x = torch.randn(64, 32)
        y = x.sum(dim=1, keepdim=True)  # learnable target
        loss = torch.nn.functional.mse_loss(model(x), y)
        opt.zero_grad()
        loss.backward()  # all-reduce of gradients happens here
        opt.step()
        if rank == args.slow_rank:
            time.sleep(0.2)
        if step % 10 == 0 and rank == 0:
            print(f"step {step} loss {loss.item():.4f} world {world}", flush=True)
        if step % args.every == 0:
            if rank == 0:
                buf = io.BytesIO()
                torch.save(model.module.state_dict(), buf)
                ck.write(args.ckpt, step, {"model": buf.getvalue()})  # shard, then manifest
                ck.prune(args.ckpt, keep=3)
            dist.barrier()
    dist.destroy_process_group()


if __name__ == "__main__":
    main()
