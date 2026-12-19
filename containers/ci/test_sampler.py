"""E2E check run as a Slurm job on the HRES resource fake_brisbane.

Checks that the TaskProlog exported the QRMI environment that qrmi_hres.lua
wrote for the job, then runs a Bell circuit through QRMI on the simulated
IBM Quantum System and checks the counts. Prints "E2E RESULT: PASS" on success.
"""

import os
import sys
import warnings

from qiskit import QuantumCircuit
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager

from qrmi import QRMIService  # pylint: disable=no-name-in-module
from qrmi.primitives.ibm import get_backend

RESOURCE = os.environ.get("E2E_RESOURCE", "fake_brisbane")
SHOTS = 1024


def fail(msg):
    print(f"E2E RESULT: FAIL: {msg}", flush=True)
    sys.exit(1)


# 1. Environment set by the TaskProlog (names only, never values).
names = sorted(k for k in os.environ if k.startswith(("QRMI_", f"{RESOURCE}_")))
print("QRMI variables in the job:", ", ".join(names))
if RESOURCE not in os.environ.get("QRMI_JOB_QPU_RESOURCES", "").split(","):
    fail(f"QRMI_JOB_QPU_RESOURCES does not list {RESOURCE}")
for key in (
    "QRMI_JOB_ACQUISITION_TOKEN",
    "QRMI_JOB_TIMEOUT_SECONDS",
    "QRMI_IBM_QS_ENDPOINT",
    "QRMI_IBM_QS_IAM_APIKEY",
    "QRMI_IBM_QS_AWS_ACCESS_KEY_ID",
):
    if not os.environ.get(f"{RESOURCE}_{key}"):
        fail(f"{RESOURCE}_{key} is not set")

# 2. Resource from the job environment.
resources = {r.resource_id(): r for r in QRMIService().resources()}
print("Available resources:", list(resources))
if RESOURCE not in resources:
    fail(f"QRMIService does not list {RESOURCE}")
qrmi = resources[RESOURCE]
print("Metadata:", qrmi.metadata())

# 3. Bell circuit.
qc = QuantumCircuit(2, 2)
qc.h(0)
qc.cx(0, 1)
qc.measure([0, 1], [0, 1])
backend = get_backend(qrmi)
isa = generate_preset_pass_manager(optimization_level=1, target=backend.target).run(qc)
print("ISA ops:", dict(isa.count_ops()))

# E2E_SAMPLER=executor (default): ExecutorSampler, the "executor" program.
# E2E_SAMPLER=sampler: the deprecated SamplerV2, the "sampler" program.
if os.environ.get("E2E_SAMPLER", "executor") == "executor":
    from qrmi.primitives.ibm import ExecutorSampler

    job = ExecutorSampler(backend).run([isa], shots=SHOTS)
else:
    from qrmi.primitives.ibm import SamplerV2

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FutureWarning)
        sampler = SamplerV2(qrmi)
    job = sampler.run([isa], shots=SHOTS)

print("Job ID:", job.job_id())
try:
    counts = job.result()[0].data.c.get_counts()
except Exception as err:  # pylint: disable=broad-except
    try:
        print(qrmi.task_logs(job.job_id()))
    except Exception:  # pylint: disable=broad-except
        pass
    fail(f"job failed: {err}")

print("Counts:", counts)
total = sum(counts.values())
if total != SHOTS:
    fail(f"expected {SHOTS} shots, got {total}")
correlated = (counts.get("00", 0) + counts.get("11", 0)) / total
print(f"P(00)+P(11) = {correlated:.3f}")
if correlated < 0.8:
    fail("Bell state correlation below 0.8")

print("E2E RESULT: PASS", flush=True)
