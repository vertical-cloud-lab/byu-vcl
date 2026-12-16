## Smoke test 20261206T033849Z

**Jobs** (Slurm accounting when the results were packed; times UTC):

| Job | Name | Partition | QOS | Node | State | Submitted | Queue wait | Run time |
|---|---|---|---|---|---|---|---|---|
| 16104388 | vcl-smoke-gpu | m13l | gpu | m13l-1-1 | COMPLETED | 2026-12-06 03:38:49 | 0 s | 00:00:48 |
| 16104387_0 | vcl-smoke-cpu | m8 | normal | m8-17-1 | COMPLETED | 2026-12-06 03:38:49 | 0 s | 00:00:09 |
| 16104387_1 | vcl-smoke-cpu | m8 | normal | m8-17-1 | COMPLETED | 2026-12-06 03:38:49 | 0 s | 00:00:08 |
| 16104387_2 | vcl-smoke-cpu | m8 | normal | m8-17-1 | COMPLETED | 2026-12-06 03:38:49 | 0 s | 00:00:09 |
| 16104387_3 | vcl-smoke-cpu | m8 | normal | m8-17-10 | COMPLETED | 2026-12-06 03:38:49 | 0 s | 00:00:07 |

**CPU array:** 4 of 4 tasks reported.

| Task | Node | CPU | CPUs | Seconds |
|---|---|---|---|---|
| 0 | m8-17-1 | Intel(R) Xeon(R) CPU E5-2670 v3 @ 2.30GHz | 1 | 1.3 |
| 1 | m8-17-1 | Intel(R) Xeon(R) CPU E5-2670 v3 @ 2.30GHz | 1 | 1.27 |
| 2 | m8-17-1 | Intel(R) Xeon(R) CPU E5-2670 v3 @ 2.30GHz | 1 | 1.26 |
| 3 | m8-17-10 | Intel(R) Xeon(R) CPU E5-2670 v3 @ 2.30GHz | 1 | 1.45 |

**GPU job:**

| Check | Result |
|---|---|
| Node, GPU, driver | m13l-1-1: NVIDIA L40S (46068 MiB), driver 580.196.07 |
| PyTorch | 2.14.1+cu126 (CUDA 12.6) on NVIDIA L40S, capability 8.9; float64 matmul vs CPU, max relative error 3.867446551391428e-15; float32 43.2 TFLOP/s; ok |
| Blender | 5.2.5 LTS: Cycles on OPTIX (NVIDIA L40S), 640x360 at 64 samples in 3.22 s |
| Vulkan and EGL (Unreal, EEVEE) | NVIDIA Vulkan ICD: /usr/share/vulkan/icd.d/nvidia_icd.x86_64.json; libvulkan: True; NVIDIA EGL: True; vulkaninfo: NVIDIA L40S, llvmpipe (LLVM 21.1.8, 256 bits) |

Blender's frame: `blender_frame.png`.
