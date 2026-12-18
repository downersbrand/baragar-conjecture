# Baragar G6: GPU/CRT replay

This is the original fused INT8 Tensor Core matrix implementation, with explicit-path replay entry points and a compact fixture. It is **not** the CPU-only review program under [reproduce](../reproduce/), and is **not** a full rerun of the 235 cases. The frozen implementation in `production/` is the byte-for-byte source snapshot rooted at SHA-256 `76099390348d5c8839f5246bbd1df78a3d0187784db5b15bf49c930bc5420d3c`; its original manifest is included.

## Environment / 実行環境

Tested on Windows x64, Python 3.13.14, RTX 5070 (compute capability 12.0), NVIDIA driver 617.42, PyTorch 2.14.1+cu130 (CUDA 13.0), NumPy 2.5.4, python-flint 0.9.0. The CUDA build must expose `torch.cuda._compile_kernel` and `torch._int_mm`, and provide NVRTC / the local NVIDIA CUDA driver. A CPU wheel will not work. Use [the official PyTorch installation selector](https://pytorch.org/get-started/locally/) for the platform and check the runtime APIs; other drivers, architectures and PyTorch builds have not been validated here. Review the source before running it.

## 1. GPUで小型ケースを最初から再現 / GPU smoke

From the repository root, in the CUDA Python environment:

```sh
python -m zipfile -e gpu/smoke-inputs.zip gpu
python gpu/gpu_replay.py smoke
```

The fixture contains hashed excerpts of the original seal and comparison data, not the old successful GPU receipt. The default mode regenerates eight BTCA2 atom levels on the GPU (DP/NTT, 14 primes), checks byte identity against the seal, builds the matrix, and runs the original fused Tensor Core implementation over 150 prime fields. Signed CRT must recover all five archived determinants; the smoke fails if any prime was sent to a CPU determinant fallback. CRT combination and comparison use exact CPU integers/FLINT; this is normal, not a fallback from the GPU matrix computation. `--archived-atoms` skips GPU atom generation only; it still runs the CUDA matrix computation. `--out new-receipt.json` records evidence and will not replace an existing file.

`smoke-inputs.zip` SHA-256: `9643583ab83367380d175a4e0e10201ca4774f176c470e55a7da85bddea3d397`.

## 2. Production-style atom tapes / GPU原子テープ

The tape adapter calls the preserved DP/NTT generator and rowwise signed CRT. The upper coefficients are computed by the exact character formula, not read from an archived output. On the bundled fixture, this was tested at N=48 with 14 primes, yielding the sealed 26,282-byte BTCA2. Its scratch tapes remain in the chosen work folder for rechecks by SHA-256 and continuation. Separate work folders for separate runs are recommended.

```sh
python gpu/generate_atoms.py --seal gpu/smoke/seal --work atom-work --levels 48 --lanes 16
```

For larger levels, point `--seal` to the **full parent G6 archive**. Use the sealed level list and budget local disk for restartable modular tapes. The all-level run and its performance have not been tested with this adapter.

## 3. Production matrix GPU/CRT / 大型ケース

Use a locally restored full sealed parent archive (metadata, manifests, reference integers for every type), plus matching regenerated BTCA2 atoms or BTCM2 matrices. The 177.8 GB evidence archive is **not** a GitHub dependency for the smoke test and has not been uploaded. The full runner needs locally available inputs for the selected cases; the GPU code verifies the matrix hash, recalculates all five bounds, computes the full required collection of modular residues, and recovers the signed integers, not just a sample. The archived expected integers are comparison targets; they are not used to generate the GPU residues.

```sh
python gpu/gpu_replay.py full --seal path/to/baragar_g6_20261118 --atoms path/to/fresh_atoms --id minus_U151_K604 --out new-gpu-receipts
```

Use `--matrices path/to/matrices` instead of `--atoms` for a matrix-input test. Repeat `--id` to select multiple cases. `--batch` and `--cache-gib` tune resource usage; start small. The frozen full route permits and counts exact per-prime FLINT fallback for exceptional pivots. The output directory must be new when using this wrapper. `TEST_RESULTS.json` captures the measured cases.

## Tested on RTX 5070 / 実機検証

| Case | Matrix rows × columns | Matrix prime fields | Signed integers | CPU fallback fields |
|---|---:|---:|---:|---:|
| `minus_R3_K48` (fresh CUDA atoms) | 54 × 46 | 150 | 5 | 0 |
| `minus_R17_K102` (sealed matrix input) | 120 × 100 | 807 | 5 | 0 |
| `minus_U151_K604` (sealed atom input) | 750 × 602 | 27,121 | 5 | 0 |

[Machine-readable results](TEST_RESULTS.json). K604 was a full per-case CRT run with four already-sealed BTCA2 input levels; it was not a fresh generation of those four levels.

## Folder paths / フォルダの指定

On 2026-12-18 the default folders in `atom-generation/code/assemble.py`, `join_atoms.py` and `low_tape.py` were changed from absolute paths on the original machine to the environment variables `BARAGAR_G6_SEAL` (sealed parent archive, default `baragar_g6_20261118`) and `BARAGAR_G6_WORK` (work folder, default `baragar_g6_235_20261118`). Nothing else in these files was changed, and `generate_atoms.py` sets both folders from its own arguments. `production/run.py` is left byte-for-byte unchanged because its SHA-256 is pinned in `production/SOURCE_MANIFEST.json` and in the measured results; its built-in default folder is only a fallback, and `gpu_replay.py full` always passes `--seal` and the input folder (`--atoms` or `--matrices`) explicitly.

原子生成の3本は、元の計算機の絶対パスを環境変数 `BARAGAR_G6_SEAL`・`BARAGAR_G6_WORK` に置き換えました（それ以外は無変更）。`production/run.py` は SHA-256 が記録された保存版なので変更していません。使うときは `--seal` などでフォルダを指定します。

## Scope / 主張の範囲

このGPU版は、原子生成と行列式のGPU/CRT再現の入口を提供します。低域・中間域について既に保存された計算機支援証明と、今回のGPU実機での再実行範囲は区別します。全235型の一括再実行、上側の解析評価・命題A.17、全素数のLean形式化はこの報告には含みません。未収録の大容量出力を、GitHub上で検証済みとは記載しません。
