"""The primary-key generator must not collide across concurrent writers.

This is the regression guard for the failure these ids were changed to fix. The
previous snowflake generator derived uniqueness entirely from coordination — one
instance id from a single env var, one in-process sequence counter — so the
gunicorn workers production runs (`--workers ${WEB_CONCURRENCY:-3}`) all shared
instance id 1 and restarted their per-millisecond sequences together. Measured
before the change: three processes at ~20 ids/sec collided on 31% of ids, and at
~500/sec on 59%, each collision surfacing as a duplicate-key 500.

UUIDv7 takes its uniqueness from 74 random bits instead, so no coordination is
needed. The process test below reproduces the deployment shape that broke: real
separate processes, held at a barrier so they generate at the same time rather
than one after another. Replaying the old scheme through the same harness
collides on ~67% of ids, so the test genuinely fails against the bug it guards.
"""

import multiprocessing
import os
import threading
from typing import cast
from uuid import UUID

WORKERS = 3
IDS_PER_WORKER = 500


def _generate_ids(count: int) -> list[UUID]:
    """Generate ids exactly as an INSERT would, through the field default.

    Sets Django up first and imports inside the call because a worker process is
    spawned rather than forked, and would otherwise start with no app registry.
    """
    import django

    django.setup()

    from django.db.models import Field

    from core.mixins import UuidMixin

    generate = cast(Field, UuidMixin._meta.get_field("id")).default
    return [generate() for _ in range(count)]


def _generate_into(barrier, queue, count: int) -> None:
    barrier.wait()
    queue.put((os.getpid(), _generate_ids(count)))


def test_primary_keys__when_generated_across_processes__then_all_distinct():
    context = multiprocessing.get_context("spawn")
    barrier = context.Barrier(WORKERS)
    queue = context.Queue()
    workers = [
        context.Process(target=_generate_into, args=(barrier, queue, IDS_PER_WORKER))
        for _ in range(WORKERS)
    ]
    for worker in workers:
        worker.start()
    # Drain before joining: a worker blocks on a full pipe until its batch is read.
    results = [queue.get() for _ in workers]
    for worker in workers:
        worker.join()

    pids = {pid for pid, _ in results}
    ids = [generated for _, batch in results for generated in batch]
    assert len(pids) == WORKERS, "workers shared a process, so nothing overlapped"
    assert len(ids) == WORKERS * IDS_PER_WORKER
    assert len(set(ids)) == len(ids)
    assert all(generated.version == 7 for generated in ids)


def test_primary_keys__when_generated_across_threads__then_all_distinct():
    barrier = threading.Barrier(WORKERS)
    batches: list[list[UUID]] = []
    lock = threading.Lock()

    def run() -> None:
        barrier.wait()
        generated = _generate_ids(IDS_PER_WORKER)
        with lock:
            batches.append(generated)

    threads = [threading.Thread(target=run) for _ in range(WORKERS)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    ids = [generated for batch in batches for generated in batch]
    assert len(set(ids)) == WORKERS * IDS_PER_WORKER


def test_primary_keys__when_generated_in_sequence__then_time_ordered():
    """UUIDv7's millisecond prefix is what keeps `-id` a valid tie-break on
    time-ordered queries and keeps index
    locality; a UUIDv4 would have broken both silently."""
    ids = _generate_ids(1000)

    assert ids == sorted(ids)
