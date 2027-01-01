"""M10 local clean-package acceptance; independent external reproduction not claimed."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,platform,re,ctypes,ctypes.util
from atlas_bench.validation import validate_bundle
from atlas_constraints.qa import from_bundle as arithmetic_qa
from atlas_evidence.qa import from_bundle as evidence_qa
from atlas_proofs.experiment import study
from atlas_systemic.__main__ import run as network_run

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def reproduce(root,source_commit,source_tree):
    root=root.resolve();ex=root/"experiments"
    tests=subprocess.run([sys.executable,"-m","unittest","discover","-s",str(root/"tests"),"-v"],
                         cwd=root,capture_output=True,text=True,check=True)
    match=re.search(r"Ran (\d+) tests",tests.stderr+tests.stdout)
    if not match:raise AssertionError("test count absent")
    m2=validate_bundle(root/"benchmark/example")
    m3=arithmetic_qa(root/"benchmark/example");m4=evidence_qa(root/"benchmark/example")
    if m2["totals"]["cases"]!=12 or m3["cases"]!=12 or m4["case_views"]!=12:
        raise AssertionError("example case count")
    dv=json.loads((ex/"M7_DEVELOPMENT.json").read_text())
    pv=json.loads((ex/"M6_PILOT_RESULTS.json").read_text())
    plan=json.loads((ex/"M6_PILOT_PLAN.json").read_text())
    key=bytes.fromhex(pv["pilot_root_revealed_after_run"])
    if hashlib.sha256(key).hexdigest()!=plan["root_sha256"]:raise AssertionError("pilot commitment")
    for report,root_material in ((dv,None),(pv,key)):
        repeat=study(report["seed_clusters"],root_material)
        for k in ("case_views","states","clean","pair_false_favorable_delta","pair_clean_directional_coverage_delta"):
            if repeat[k]!=report[k]:raise AssertionError("experimental count mismatch "+k)
    expected=json.loads((ex/"M8_M9_RESULTS.json").read_text())
    actual=network_run(json.loads((root/"reports/qa.json").read_text()))
    if actual["m8"]["rows"]!=expected["m8"]["rows"] or actual["m9"]!=expected["m9"]:
        raise AssertionError("network/retrospective result differs")
    sodium=ctypes.CDLL(ctypes.util.find_library("sodium"));sodium.sodium_version_string.restype=ctypes.c_char_p
    return {"source_commit":source_commit,"source_tree":source_tree,"tests_passed":int(match.group(1)),
            "m2_m3_m4_example_cases":12,"development_and_pilot_reproduced":True,
            "randomized_proofs_verified_on_repeat":True,"m8_exact_cases_reproduced":actual["m8"]["checked_cases"],
            "m9_m1_summary_and_scenarios_reproduced":True,"python":platform.python_version(),
            "libsodium":sodium.sodium_version_string().decode(),
            "files":{str(p.relative_to(root)):{"sha256":sha(p),"bytes":p.stat().st_size}
                     for p in sorted(root.rglob("*")) if p.is_file() and "__pycache__" not in p.parts and p.suffix!=".pyc"},
            "limitations":"same environment and agent, fresh archive; not independent external reproduction; raw M1 and restricted market rows excluded; runtime/proof bytes/randomness not frozen"}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--atlas",type=Path,required=True)
    p.add_argument("--source-commit",required=True);p.add_argument("--source-tree",required=True)
    a=p.parse_args();print(json.dumps(reproduce(a.atlas,a.source_commit,a.source_tree),indent=2,sort_keys=True))
