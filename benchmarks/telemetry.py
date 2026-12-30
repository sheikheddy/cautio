"""Benchmark Cautio folder search on synthetic, segmented telemetry (Linux/macOS)."""

import argparse
import os
from pathlib import Path
import platform
import resource
import statistics
import subprocess
import sys
import tempfile
import time


def generate_trace(directory):
    for segment in range(128):
        with (directory / f"seg-{segment:04}.txt").open("w", encoding="ascii") as out:
            for row in range(128):
                seq = segment * 128 + row
                action = "checkpointXray" if (segment, row) == (73, 65) else "powerMeasure"
                out.write(
                    f'{{"seq":{seq},"t_ms":{seq * 10},"gpu":{seq % 8},'
                    f'"event":"{action}","watts":{155 + seq % 97}}}\n'
                )


def benchmark(exe, home):
    trace = home / "trace"
    trace.mkdir()
    cache = home / "cache"
    env = dict(os.environ, HOME=str(home), CAUTIO_CACHE_DIR=str(cache), CAUTIO_LOG_QUERIES="0")
    generate_trace(trace)
    paths = sorted(p.name for p in trace.iterdir())
    marker = "seg-0073.txt"
    print(platform.system(), platform.machine(), "executable bytes", exe.stat().st_size)
    print("Source bytes", sum(p.stat().st_size for p in trace.iterdir()))

    def run(*args, repeats=1, expected=None):
        durations = []
        for _ in range(repeats):
            start = time.perf_counter_ns()
            result = subprocess.run(
                [exe, *args, trace], env=env, stdout=subprocess.PIPE, check=True
            )
            durations.append((time.perf_counter_ns() - start) / 1e6)
            if args[0] == "search":
                hits = sorted(line.split("\t", 3)[3] for line in result.stdout.decode().splitlines())
                if expected is not None and hits != expected:
                    raise RuntimeError(f"Unexpected files for {args}: {hits}")
        print(
            f"{' '.join(args)} (n={repeats})  median {statistics.median(durations):.2f} ms  "
            f"range {min(durations):.2f}–{max(durations):.2f} ms",
            flush=True,
        )
        if args[0] == "search":
            return hits

    run("index")
    index, = cache.rglob("text.sqlite3")
    print("Index bytes", index.stat().st_size)
    run("search", "checkpointXray", repeats=11, expected=[marker])
    run("search", "powerMeasure", repeats=5, expected=paths)
    run("search", "-r", "[0-9]{10}", repeats=5, expected=[])

    # Report stale results without making them a requirement for future versions.
    target = trace / marker
    before = target.stat()
    target.write_bytes(target.read_bytes().replace(b"checkpointXray", b"checkpointTest"))
    os.utime(target, ns=(before.st_atime_ns, before.st_mtime_ns))
    if target.stat().st_mtime_ns != before.st_mtime_ns:
        raise RuntimeError("Could not restore the original modification time")
    old = run("search", "checkpointXray")
    new = run("search", "checkpointTest")
    print("After equal-size edit with preserved mtime, old hits", old, "new hits", new)

    with target.open("a", encoding="ascii") as out:
        out.write('{"seq":17000,"event":"newMarker"}\n')
    run("search", "newMarker", expected=[marker])
    run("search", "checkpointTest", expected=[marker])
    run("search", "checkpointXray", expected=[])

    rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    print(f"Peak child RSS {rss / (1024**2 if sys.platform == 'darwin' else 1024):.2f} MiB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path, help="path to the built cautio executable")
    with tempfile.TemporaryDirectory() as directory:
        benchmark(parser.parse_args().binary.resolve(strict=True), Path(directory))
