"""Re-run every simulation behind the note's tables and figures, in dependency order.

Each step runs one script in its own process and writes its console output to
../sim/runs/rerun_logs/<step>.txt; a step that finished is skipped on the next call unless
--force is given.  The design parameters follow the clamp across the drivers' link and the
RB1 values of clamp_bias.py; full-power sines settle for hvamp_sim.SINE_SETTLE first.

Usage: python rerun_all.py [--force] [--list] [step-prefix ...]
"""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOGS = HERE.parent / "sim" / "runs" / "rerun_logs"

A = ["rt=66.5", "rc=100", "re=100", "cc=3p", "rb1=2.742k", "ilim=1"]
B = ["ri=135", "rx=3.3", "rb1=2.827k", "ilim=1", "rf=1500", "rg=38.46"]

STEPS = [
    # designs A and B: loop gain, AC response (Table 5, Figures 8 and 11), large signal and noise
    ("01_tune2_A", "tune2.py", ["vfa", "47", "v2_ilim", *A]),
    ("02_tune2_B", "tune2.py", ["cfa", "47", "v2_rf=1500", *B]),
    ("03_perf_A", "perf.py", ["vfa", "mje15034", "47", *A]),
    ("04_perf_B", "perf.py", ["cfa", "mje15034", "47", *B]),
    # Section 5.5: a second output pair on the same drivers, 25 mA per pair, clamp re-set
    ("05_perf_A_2pairs", "perf.py", ["vfa", "mje15034", "47", "rt=66.5", "rc=100", "re=100", "cc=3p",
                                     "rb1=2.62k", "ilim=1", "n_out=2", "clamp_ra=702"]),
    ("06_servo", "servo_check.py", []),
    ("07_overload_A", "overload.py", ["vfa", *A]),
    # Section 3 and 3.5: operating points, node impedance, loop split, pole plan
    ("08_value_rationale", "value_rationale_numbers.py", []),
    ("09_node_impedance_A", "node_impedance.py", ["A"]),
    ("10_node_impedance_B", "node_impedance.py", ["B"]),
    ("11_pole_budget", "pole_budget.py", []),
    ("12_pole_plan", "pole_plan.py", []),
    # Section 5.7, Table 8: the in-production substitutes
    ("13_swap_A_ksc", "swap_runs.py", ["A_ksc"]),
    ("14_swap_A_fztin_kt", "swap_runs.py", ["A_fztin_kt"]),
    ("15_swap_A_fzt_kt", "swap_runs.py", ["A_fzt_kt"]),
    ("16_swap_A_fzt", "swap_runs.py", ["A_fzt"]),
    ("17_swap_A2", "swap_runs.py", ["A_fzt", "n_drv=2", "rd=100"]),
    ("18_swap_B_fztin_kt", "swap_runs.py", ["B_fztin_kt"]),
    ("19_swap_B_fzt_kt", "swap_runs.py", ["B_fzt_kt"]),
    ("20_swap_B_fzt", "swap_runs.py", ["B_fzt"]),
    # Sections 5.8 and 5.9: four modules and the bridges
    ("21_parallel_A1x4", "parallel_sim.py", ["A1x4", "loop", "ac", "step", "sine", "noise"]),
    ("22_parallel_A1x4_mis", "parallel_sim.py", ["A1x4_mis", "op", "step", "sine"]),
    ("23_parallel_A1x4_op", "parallel_sim.py", ["A1x4", "op"]),
    ("24_bridge_B2", "bridge_sim.py", ["B2"]),
    ("25_bridge_B4", "bridge_sim.py", ["B4"]),
    ("26_soa_ratio", "soa_ratio_saved.py", []),
    # Section 5.10: design C
    ("27_opamp_both", "opamp_front_end.py", ["both", "large"]),
    ("28_opamp_C2_vce11.26", "opamp_front_end.py", ["opc2", "large", "vce=11.26"]),
    ("29_opamp_C2_vce11.34", "opamp_front_end.py", ["opc2", "large", "vce=11.34"]),
    ("30_opamp_C2_vce11.3", "opamp_front_end.py", ["opc2", "large", "vce=11.3"]),
    ("31_gain_allocation", "gain_allocation.py", []),
    ("32_distortion_trace", "distortion_trace.py", []),
    ("33_distortion_mechanism", "distortion_mechanism.py", []),
    # Section 6.2: the MOSFET output pair, with the bipolar pair in the same runs
    ("34_mos_loop", "mosfet_output_stage.py", ["loop"]),
    ("35_mos_gate", "mosfet_output_stage.py", ["gate"]),
    ("36_mos_crss", "mosfet_output_stage.py", ["crss"]),
    ("37_mos_swing", "mosfet_output_stage.py", ["swing"]),
    ("38_mos_ro", "mosfet_output_stage.py", ["ro"]),
    ("39_mos_edge", "mosfet_output_stage.py", ["edge"]),
    ("40_mos_large", "mosfet_output_stage.py", ["large"]),
    ("41_mos_cross", "mosfet_cross_conduction.py", []),
    ("42_mos_numbers", "mosfet_numbers.py", []),
    # Sections 5.9, 5.10 and 5.11: the limiters during the steps, and the harmonics' phases
    ("43_bridge_step_probe", "bridge_step_probe.py", []),
    ("44_step_limiter_probe", "step_limiter_probe.py", []),
    ("45_harmonic_phases", "harmonic_phases.py", []),
    # Section 5.12: the second harmonic's trace and the distortion sweeps
    ("46_h2_trace", "h2_trace.py", []),
    ("47_h2_amplitudes", "h2_trace.py", ["amplitudes"]),
    ("48_h2_waveforms", "h2_waveforms.py", []),
    ("49_h2_tau", "h2_waveforms.py", ["tau"]),
    ("50_distortion_sweeps", "distortion_sweeps.py", []),
    ("51_distortion_sweeps_long3", "distortion_sweeps.py", ["long3"]),
    ("52_distortion_model_sweep", "distortion_model_sweep.py", []),
]


def main():
    args = sys.argv[1:]
    force = "--force" in args
    if "--list" in args:
        for name, script, a in STEPS:
            print(f"{name:26s} python {script} {' '.join(a)}")
        return
    prefixes = [a for a in args if not a.startswith("--")]
    LOGS.mkdir(parents=True, exist_ok=True)
    for name, script, a in STEPS:
        if prefixes and not any(name.startswith(p) for p in prefixes):
            continue
        log = LOGS / f"{name}.txt"
        done = LOGS / f"{name}.done"
        if done.exists() and not force:
            print(f"{name}: done before, skipped", flush=True)
            continue
        t0 = time.time()
        with open(log, "w", encoding="utf-8", newline="\n") as fh:
            r = subprocess.run([sys.executable, "-u", script, *a], cwd=HERE, stdout=fh, stderr=subprocess.STDOUT)
        dt = time.time() - t0
        if r.returncode == 0:
            done.write_text(f"{dt:.0f} s\n", encoding="utf-8")
        print(f"{name}: exit {r.returncode} after {dt:.0f} s", flush=True)


if __name__ == "__main__":
    main()
