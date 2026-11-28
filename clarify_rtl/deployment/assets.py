"""Resolve release assets relative to the installation, never the original server."""
import json
from pathlib import Path

PROJECT_ROOT=Path(__file__).resolve().parents[1]


def load_assets(root=None):
    root=Path(root or PROJECT_ROOT).resolve()
    manifest=root/'models/manifest.json'
    if not manifest.is_file():
        raise FileNotFoundError('Missing models/manifest.json; unpack the complete runtime release including models/.')
    data=json.loads(manifest.read_text(encoding='utf-8'))
    result=dict(data)
    for key in ('checkpoint','calibrator','encoder_path'):
        relative=Path(data[key])
        if relative.is_absolute() or '..' in relative.parts:
            raise ValueError('Model manifest paths must remain inside the release: '+key)
        result[key]=root/relative
        if not result[key].exists():raise FileNotFoundError(str(result[key]))
    return result


def has_option(args,name):
    return any(arg==name or arg.startswith(name+'=') for arg in args)


def pipeline_arguments(args,root=None):
    args=list(args)
    if '--help' in args or '-h' in args or '--no-assumption-analysis' in args:
        return args
    supplied_checkpoint=has_option(args,'--c1-checkpoint')
    if supplied_checkpoint:return args
    assets=load_assets(root)
    defaults={'--c1-checkpoint':str(assets['checkpoint']), '--c1-encoder-path':str(assets['encoder_path']),
        '--c1-horizon':str(assets['horizon']), '--c1-solver-timeout-ms':str(assets['solver_timeout_ms'])}
    # Custom checkpoint callers supply its matching encoder/horizon/calibrator.
    for name,value in defaults.items():
        if not has_option(args,name):args += [name,value]
    if not has_option(args,'--c1-calibrator'):args += ['--c1-calibrator',str(assets['calibrator'])]
    if '--c1-bounded' not in args:args.append('--c1-bounded')
    return args
