# Running ClarifyRTL

## Install dependencies

Run these commands from the repository root. Use CPython 3.10 for the launcher and for rebuilding it.

```bash
python3.10 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r clarify_rtl/requirements.txt
```

Install Verilator for RTL lint and simulation. Put `verilator`, `iverilog`, and `vvp` on `PATH` for the Tempo26 frontend. In `configs/default.yaml`, set `rtl.verilator` to your Verilator executable and `formal.yosys` to your Yosys executable if you want the optional bounded check. For JasperGold, set the SSH connection and tool paths under `formal` and confirm that you can connect to the host.

## Configure the API and check the environment

```bash
export OPENAI_API_KEY='<your API key>'
export OPENAI_BASE_URL='https://api.openai.com/v1'
export OPENAI_MODEL='<your model ID>'

python3 clarify_rtl.py --info
python3 clarify_rtl.py check-env
```

Set the URL and model ID for your OpenAI-compatible provider. For matrix runs, export the key for each provider you select. DeepSeek uses `DEEPSEEK_API_KEY`, Qwen uses `DAG_API_KEY`, MiMo uses `AGI_API_KEY`, and GLM uses `AGI_API_KEY_2`.

## Run one case or a dataset

Place the case manifest and its files under `datasets/error_cases/`, or point `run.case_root` in the config to your case directory. For a single case, replace `<case_name>` with a name from the manifest, such as `alu_muldiv`.

```bash
python3 clarify_rtl.py run-case <case_name> --arm A2_ranked_prune --config configs/default.yaml
```

```bash
python3 clarify_rtl.py run-case --all --dataset Tempo26 --arm A2_ranked_prune --config configs/default.yaml
python3 clarify_rtl.py run-case --all --dataset RTLLM --arm A2_ranked_prune --config configs/default.yaml
python3 clarify_rtl.py run-case --all --dataset VerilogEval --arm A2_ranked_prune --config configs/default.yaml
```

The default case output directory is `runs/`. If you move the launcher, set `CLARIFY_RTL_WORKSPACE` to the directory that holds your data, configs, and outputs.

## Run and report on an experiment matrix

Place the paired inputs in `experiments/data/group1/` and `experiments/data/group2/`. If you have the pair manifests, run `python3 experiments/build_runner_cases.py` to create `experiments/runner_cases/manifest.json` and its case files. Use the same tag for both matrices and the reports.

```bash
python3 clarify_rtl.py run-matrix --families rtllm,verilogeval,tempo --models deepseek,qwen --repeats 1 --tag run1
python3 clarify_rtl.py run-baselines --tools spec_llm --models deepseek,qwen --repeats 1 --tag run1
python3 clarify_rtl.py collect --tag run1
python3 clarify_rtl.py analyze --tag run1
```

Reports are written to `experiments/runs/`. Add `--dry-run` to either matrix command to preview its jobs.

For AutoChip, set `CLARIFY_RTL_BASELINES_ROOT` to the directory containing the `AutoChip` checkout, or place the checkout at `baselines/spec2rtl/AutoChip` inside the repository.

For CPPL, use a Python 3.10 environment at `experiments/adapters/.venv_cppl/` and install the CPPL package into it.

## Run the frontend or core pipeline

For the Tempo26 frontend, keep the case manifest at `frontend/spec_ir_rtl/tempo_cases.json` and place the specifications, reference RTL, and testbenches under `benchmarks/vortex/`. Use `--data-root` to point to a different benchmark directory.

```bash
python3 clarify_rtl.py run-frontend --list
python3 clarify_rtl.py run-frontend --case alu_muldiv --jobs 1
python3 clarify_rtl.py run-c1 path/to/spec.md --generation-dir runs/core --no-assumption-analysis
```

For trained C1 analysis, put the model manifest and its assets under `clarify_rtl/models/` and omit `--no-assumption-analysis`. You can also supply the model files with `--c1-checkpoint`, `--c1-encoder-path`, and `--c1-calibrator`.

## Run from source or rebuild the launcher

```bash
python3 clarify_rtl/question_dag/src/run_case.py alu_muldiv --arm A2_ranked_prune --config configs/default.yaml
python3 experiments/run_ours_matrix.py --help
python3 frontend/spec_ir_rtl/run_tempo.py --help
python3 clarify_rtl/run_c1.py --help
python3 clarify_rtl/tools/build_bundle.py
```
