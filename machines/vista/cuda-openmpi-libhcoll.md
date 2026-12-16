---
title: Vista's CUDA-aware Open MPI needs libhcoll from the NVHPC bundle on the library path
summary: The nvidia26/cuda13 Open MPI builds (5.0.9 and 5.0.11) need libhcoll.so.1 and libocoms.so.0, which no loaded module puts on the library path, so ompi_info and any link through the MPI wrappers fail. Adding the NVHPC bundle's hcoll directory to LD_LIBRARY_PATH at build and run time fixes it with GPU-Direct RDMA left on.
scope: [machine:vista]
load_when: Building or running against a cuda13 Open MPI module on Vista, or seeing libhcoll.so.1 or libocoms.so.0 reported missing by the linker, by ompi_info, or at launch.
evidence: experiment
sources:
  - operator's screened build and run records
observed: "2026-12-16"
observed_on:
  machine: vista
  node_type: gpu-gh200
  toolchain:
    nvhpc: "26.1"
    cuda: "13.1, 13.3"
    openmpi: "5.0.9, 5.0.11 (nvidia26/cuda13)"
    ucx: "1.22.0"
---

# Vista's CUDA-aware Open MPI needs `libhcoll` on the library path

## Symptom

With `nvidia/26.1 cuda/13.1 openmpi/5.0.9` loaded, the modules of the validated cuda13 stacks,
or with `nvidia/26.1 cuda/13.3 openmpi/5.0.11`:

- `ompi_info` stops with `libhcoll.so.1: cannot open shared object file`;
- a link through the MPI compiler wrappers reports `libhcoll.so.1` and `libocoms.so.0` as not
  found, needed by the module's `libmpi.so`, and fails. Seen with the 5.0.11 modules on a login
  node and on a compute node.

## Cause

The `libmpi.so` of both builds lists the two libraries as needed, and no loaded module puts
their directory on the loader's search path. They exist inside the NVHPC bundle:

```text
/home1/apps/nvidia/Linux_aarch64/26.1/comm_libs/13.1/hpcx/hpcx-2.25.1/hcoll/lib
```

The validation of 2026-09-28 resolved every library without this directory, so the site
changed in between. What changed is **not established**.

The Open MPI module without CUDA support (`nvidia/26.1 openmpi/5.0.11` with no `cuda` module)
has no missing library and no accelerator support. Using it to get past the link gives up
GPU-Direct RDMA; see
[`../../conventions/capability-preserving-fixes.md`](../../conventions/capability-preserving-fixes.md).

## Fix

After loading the modules, at build time and in the job:

```bash
export LD_LIBRARY_PATH=/home1/apps/nvidia/Linux_aarch64/26.1/comm_libs/13.1/hpcx/hpcx-2.25.1/hcoll/lib:$LD_LIBRARY_PATH
```

`[experiment]` With the validated modules loaded on a login node and only this variable
changed: without the directory `ompi_info` fails as above; with it `ompi_info` runs and
`libmpi.so` resolves every library.

With it, QUDA and MILC `ks_spectrum_hisq` built on the validated modules, and one four-node run
of the upstream sample input completed with `QUDA_ENABLE_GDR=1`: all 24 solves converged, `ldd`
on the compute node showed no unresolved library, and UCX's protocol tables recorded
`rendezvous data fetch into cuda/GPU0 from cuda`.

Have the job script stop before the launch when the directory's `libhcoll.so.1` is unreadable
or `ldd` on the executable reports `not found`.

Bundles 26.3, 26.9 and 26.11 carry a directory of the same shape, with other toolkit and HPC-X
versions in the path. They were not tried.

## Not established

- Whether a job on the 5.0.9 modules fails at launch without the directory. No such job ran.
- The accelerator component as `ompi_info` reports it on a GPU node. The evidence that GPU-aware
  transfers happened is the UCX table line above.

## Also seen on 2026-12-16

- **The same modules now load `ucx/1.22.0`**, and the run reported UCX 1.22.0 from that module's
  directory. The cuda13 stacks record 1.20.0. One four-node run showed GPU-to-GPU rendezvous
  fetches under 1.22.0; that is one observation, not a new validation of the stacks.
- **A login-node build works at low parallelism.** QUDA at 4 parallel jobs took about 31
  minutes, and the MILC link ran there too.
