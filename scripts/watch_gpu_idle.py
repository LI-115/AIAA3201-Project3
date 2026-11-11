"""Read-only GPU gate: wait for low usage and no unapproved compute processes."""
import argparse
import csv
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import subprocess
import time


def snapshot(gpu=0):
    common = ['nvidia-smi', '--id', str(gpu), '--format=csv,noheader,nounits']
    gpu_text = subprocess.check_output(common + ['--query-gpu=memory.used,utilization.gpu'], text=True, timeout=10)
    process_text = subprocess.check_output(common + ['--query-compute-apps=pid,used_gpu_memory'], text=True, timeout=10)
    rows = list(csv.reader(io.StringIO(gpu_text.strip())))
    if len(rows) != 1:
        raise ValueError('Expected exactly one selected GPU')
    processes = []
    for row in csv.reader(io.StringIO(process_text.strip())):
        if row:
            processes.append({'pid': int(row[0]), 'memory_mib': int(row[1])})
    return {'timestamp_utc': datetime.now(timezone.utc).isoformat(),
            'gpu_index': gpu, 'memory_used_mib': int(rows[0][0]),
            'utilization_percent': int(rows[0][1]), 'processes': processes}


def idle(state, allowed_pids, max_memory_mib=2048):
    return (state['utilization_percent'] == 0 and state['memory_used_mib'] <= max_memory_mib
            and all(p['pid'] in allowed_pids for p in state['processes']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gpu', type=int, default=0)
    parser.add_argument('--allow-pid', type=int, action='append', default=[])
    parser.add_argument('--max-memory-mib', type=int, default=2048)
    parser.add_argument('--interval', type=float, default=15.)
    parser.add_argument('--stable-samples', type=int, default=3)
    parser.add_argument('--timeout', type=float, default=7200.)
    parser.add_argument('--log', type=Path, required=True)
    parser.add_argument('--ready-output', type=Path, required=True)
    args = parser.parse_args()
    if args.interval <= 0 or args.stable_samples < 1 or args.timeout <= 0:
        parser.error('Interval, sample count and timeout must be positive')
    # Exclusive creation prevents mixing resource histories from separate runs.
    args.log.parent.mkdir(parents=True, exist_ok=True)
    start, consecutive, previous = time.monotonic(), 0, None
    with args.log.open('x') as stream:
        while time.monotonic() - start < args.timeout:
            state = snapshot(args.gpu)
            state['idle_condition_met'] = idle(state, set(args.allow_pid), args.max_memory_mib)
            consecutive = consecutive + 1 if state['idle_condition_met'] else 0
            state['consecutive_idle_samples'] = consecutive
            stream.write(json.dumps(state) + '\n'); stream.flush()
            signature = (state['idle_condition_met'], tuple(p['pid'] for p in state['processes']))
            if signature != previous:
                print(json.dumps({'resource_state': state}), flush=True)
                previous = signature
            if consecutive >= args.stable_samples:
                state['wait_seconds'] = time.monotonic() - start
                state['allowed_background_pids'] = args.allow_pid
                state['condition'] = 'zero utilization, bounded memory, no unapproved compute PID, stable samples'
                state['exclusive_access_guaranteed'] = False
                with args.ready_output.open('x') as output:
                    json.dump(state, output, indent=2); output.write('\n')
                print('GPU_IDLE_CONFIRMED: resource gate only, not an exclusive reservation', flush=True)
                return
            time.sleep(args.interval)
    raise SystemExit('GPU_IDLE_TIMEOUT: no inference launched')


if __name__ == '__main__':
    main()
