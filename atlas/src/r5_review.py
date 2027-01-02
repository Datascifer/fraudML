"""Offline R5 review replay: verify frozen bytes before running exposed fixtures.

Default latest R5.10–13; --full replays all eight R5 development modules.
No new seed, downloads, external financial data or pilot/confirmation.
"""
import argparse
import ctypes
import ctypes.util
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path,PurePosixPath
import re
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
MANIFEST="research/R5_REVIEW_MANIFEST.json"
REPORT="research/R5_REVIEW_RUN.json"
STUDIES=(
    ("r5_development",("R5_DEVELOPMENT_RESULTS.json",),False),
    ("r5_multinode",("R5_MULTINODE_METADATA.json","R5_MULTINODE_CLEAN_ONLY.json","R5_MULTINODE_MIXED_STRATA.json"),True),
    ("r5_caps_development",tuple(["R5_CAPS_METADATA.json"]+[f"R5_CAPS_{p}{s}.json" for p in ("CLEAN_ONLY","MIXED_STRATA") for s in ("","_HONEST","_SIGNED_UNDERSTATED")]),True),
    ("r5_domains_development",("R5_DOMAINS_RESULTS.json",),False),
    ("r5_topology_development",("R5_TOPOLOGY_RESULTS.json",),False),
    ("r5_integrated_development",("R5_INTEGRATED_RESULTS.json",),False),
    ("r5_identification_development",("R5_IDENTIFICATION_RESULTS.json",),False),
    ("r5_record_linkage_development",("R5_RECORD_LINKAGE_RESULTS.json",),False),
)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify_manifest(root=ROOT):
    raw=(root/MANIFEST).read_bytes();m=json.loads(raw)
    if m.get("profile")!="atlas-r5-review-manifest-v1" or not isinstance(m.get("files"),dict) or not m["files"]:
        raise ValueError("invalid manifest")
    if m.get("excluded")!=[MANIFEST,REPORT]:raise ValueError("unexpected exclusions")
    root=root.resolve()
    for name,digest in m["files"].items():
        p=PurePosixPath(name)
        if p.is_absolute() or ".." in p.parts or p.as_posix()!=name or name in m["excluded"]:
            raise ValueError("unsafe manifest path")
        f=root.joinpath(*p.parts)
        if not f.is_relative_to(root) or f.resolve()!=f or not f.is_file():
            raise ValueError("missing/nonregular file: "+name)
        if not isinstance(digest,str) or not re.fullmatch("[a-f0-9]{64}",digest) or sha(f)!=digest:
            raise ValueError("hash mismatch: "+name)
    return {"manifest_sha256":hashlib.sha256(raw).hexdigest(),"matched_files":len(m["files"])}

def runtime():
    lib=ctypes.CDLL(ctypes.util.find_library("sodium"))
    lib.sodium_version_string.restype=ctypes.c_char_p
    return {"python":sys.version.split()[0],"libsodium":lib.sodium_version_string().decode(),
            "packages":{k:importlib.metadata.version(k) for k in ("cryptography","pyarrow","lxml","pypdf")}}

def replay(full=False,tests=False,root=ROOT):
    result={"manifest":verify_manifest(root),"runtime":runtime(),"development_only":True,
            "fresh_pilot":False,"confirmatory":False,"independent_external":False,"replays":{}}
    env={**os.environ,"PYTHONPATH":str(root/"src"),"PYTHONDONTWRITEBYTECODE":"1"}
    selected=STUDIES if full else STUDIES[-2:]
    with tempfile.TemporaryDirectory(prefix="atlas-r5-replay-") as tmp:
        for module,files,split in selected:
            cmd=[sys.executable,"-m","atlas_systemic."+module]
            d=Path(tmp)/module;d.mkdir()
            if split:cmd.extend(["--output-dir",str(d)])
            r=subprocess.run(cmd,cwd=root,env=env,capture_output=True,check=True,timeout=900)
            if not split:(d/files[0]).write_bytes(r.stdout)
            found={p.name for p in d.iterdir()}
            if found!=set(files):raise ValueError("unexpected artifact set: "+module)
            for a in files:
                actual=sha(d/a)
                if actual!=sha(root/"research"/a):raise ValueError("replay mismatch: "+a)
                result["replays"][a]=actual
    if tests:
        r=subprocess.run([sys.executable,"-m","unittest","discover","-s","tests","-q"],
                         cwd=root,env=env,capture_output=True,check=True,timeout=900)
        count=re.search(r"Ran (\d+) tests?",r.stderr.decode())
        if not count:raise ValueError("test count not reported")
        result["tests"]={"passed_process":True,"count":int(count[1]),"summary":r.stderr.decode().splitlines()[-1]}
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest-only",action="store_true")
    p.add_argument("--full",action="store_true")
    p.add_argument("--tests",action="store_true")
    a=p.parse_args()
    if a.manifest_only and (a.full or a.tests):p.error("manifest-only cannot replay")
    result=verify_manifest() if a.manifest_only else replay(a.full,a.tests)
    print(json.dumps(result,sort_keys=True,indent=2))

if __name__=="__main__":main()
