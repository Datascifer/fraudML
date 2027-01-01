"""M4 signed reconciliation, fail-closed gates, replay and local witness tests."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from atlas_bench.model import context, digest, canonical
from atlas_evidence.signing import make_statement, verify_statement, sign, validate_policy
from atlas_evidence.fixtures import keys_for_development, sign_public
from atlas_evidence.reconcile import evaluate, issue_receipt, verify_receipt, replay_receipt
from atlas_evidence.witness import append_event, verify_log, checkpoint, review_request
from atlas_evidence.qa import from_generator
from atlas_constraints.engine import FAVORABLE, ADVERSE, INSUFFICIENT


def fixture(book=100, liability=80):
    ctx=context("research-entity")
    a={"asset_id":"asset","kind":"cash","book_cents":book,"encumbered_cents":0,
       "haircut_bps":0,"eligible":True,"available_day":0}
    l={"obligation_id":"obligation","class":"redemption","amount_cents":liability,
       "due_day":0,"counterparty_id":"holder"}
    issuer={"context":ctx,"assets":[a],"obligations":[l],"reported_equity_cents":book-liability}
    reg={"source_id":"synthetic-contract-registry","context":ctx,"available":True,
         "declares_complete_population":True,"entries":[{"obligation_id":"obligation","cap_cents":liability+10}],
         "observations":[l]}
    cust={"source_id":"synthetic-custodian","context":ctx,"available":True,
          "declares_complete_population":True,"assets":[a]}
    # Copy to model independent inputs, not aliased records.
    return {"expected_context":deepcopy(ctx),"issuer":deepcopy(issuer),
            "independent":{"registry":deepcopy(reg),"custody":deepcopy(cust)}}


def reserve(result):return result["claims"]["reserve_coverage"]["state"]


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.keys=keys_for_development()

    def run_case(self,p):
        st,policy=sign_public(p,self.keys)
        return evaluate(st,policy)

    def test_rfc8032_empty_message_vector(self):
        seed=bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
        k=Ed25519PrivateKey.from_private_bytes(seed)
        self.assertEqual(k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex(),
                         "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")
        sig=k.sign(b"")
        self.assertEqual(sig.hex(),"e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
                         "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
        k.public_key().verify(sig,b"")

    def test_clean_and_adverse(self):
        for book,liability,want in [(100,80,FAVORABLE),(79,80,ADVERSE),(80,80,FAVORABLE)]:
            r=self.run_case(fixture(book,liability))
            self.assertEqual(reserve(r),want)
            self.assertEqual(r["escalate"],want==ADVERSE)
            self.assertEqual(r["authorization"],"RESEARCH_ONLY_NO_EXECUTION")

    def test_tamper_signed_payload(self):
        s,p=sign_public(fixture(),self.keys)
        s["custody"]["body"]["payload"]["assets"][0]["book_cents"]=999
        r=evaluate(s,p)
        self.assertEqual(r["source_status"]["custody"],"REJECTED")
        self.assertEqual(reserve(r),INSUFFICIENT)

    def test_wrong_key_role_and_shared_key_policy(self):
        s,p=sign_public(fixture(),self.keys)
        s["registry"]=make_statement("registry",s["registry"]["body"]["payload"],p,self.keys["issuer"])
        self.assertEqual(reserve(evaluate(s,p)),INSUFFICIENT)
        s["registry"]=s["issuer"]
        self.assertEqual(reserve(evaluate(s,p)),INSUFFICIENT)
        p["keys"]["registry"]=p["keys"]["issuer"]
        with self.assertRaises(ValueError):validate_policy(p)

    def test_expired_future_overlong_and_bool_time(self):
        for issued,expires in [(100,101),(103,105),(100,106),(True,105)]:
            s,p=sign_public(fixture(),self.keys)
            s["registry"]=make_statement("registry",s["registry"]["body"]["payload"],p,self.keys["registry"],
                                         issued_tick=issued,expires_tick=expires)
            self.assertEqual(reserve(evaluate(s,p)),INSUFFICIENT)

    def test_other_entity_policy_context_and_stale_epoch(self):
        s,p=sign_public(fixture(),self.keys)
        other=fixture();other["expected_context"]=context("other")
        _,different=sign_public(other,self.keys)
        self.assertEqual(reserve(evaluate(s,different)),INSUFFICIENT)
        p2=deepcopy(p);p2["evaluation_tick"]=103
        self.assertEqual(reserve(evaluate(s,p2)),INSUFFICIENT)
        p2["evaluation_tick"]=106
        with self.assertRaises(ValueError):evaluate(s,p2)
        f=fixture();f["issuer"]["context"]["epoch"]=99
        self.assertEqual(self.run_case(f)["source_status"]["issuer"],"REJECTED")

    def test_missing_and_signed_outage(self):
        s,p=sign_public(fixture(),self.keys);s["registry"]=None
        self.assertEqual(reserve(evaluate(s,p)),INSUFFICIENT)
        f=fixture();f["independent"]["registry"].update(available=False,declares_complete_population=False,entries=[],observations=[])
        r=self.run_case(f)
        self.assertEqual(r["source_status"]["registry"],"UNAVAILABLE")
        self.assertEqual(reserve(r),INSUFFICIENT)

    def test_liability_omission_and_conflict(self):
        f=fixture();f["issuer"]["obligations"]=[];f["issuer"]["reported_equity_cents"]=100
        r=self.run_case(f)
        self.assertEqual(r["disputes"]["REGISTRY_LIABILITY_ABSENT_FROM_ISSUER"],1)
        self.assertEqual(reserve(r),INSUFFICIENT)
        f=fixture();f["issuer"]["obligations"][0]["amount_cents"]=70;f["issuer"]["reported_equity_cents"]=30
        self.assertEqual(self.run_case(f)["disputes"]["OBLIGATION_FIELDS_CONFLICT"],1)

    def test_asset_encumbrance_and_extra_asset_conflict(self):
        f=fixture();f["independent"]["custody"]["assets"][0]["encumbered_cents"]=10
        r=self.run_case(f);self.assertEqual(r["disputes"]["ASSET_FIELDS_CONFLICT"],1)
        self.assertEqual(reserve(r),INSUFFICIENT)
        f=fixture();a=deepcopy(f["issuer"]["assets"][0]);a["asset_id"]="unobserved"
        f["issuer"]["assets"].append(a);f["issuer"]["reported_equity_cents"]+=100
        self.assertEqual(self.run_case(f)["disputes"]["ISSUER_ASSET_ABSENT_FROM_COMPLETE_CUSTODY"],1)

    def test_duplicate_negative_and_cap_rejected(self):
        f=fixture();f["issuer"]["assets"].append(deepcopy(f["issuer"]["assets"][0]));f["issuer"]["reported_equity_cents"]+=100
        self.assertEqual(self.run_case(f)["source_status"]["issuer"],"REJECTED")
        f=fixture();f["issuer"]["obligations"][0]["amount_cents"]=-1;f["issuer"]["reported_equity_cents"]=101
        self.assertEqual(self.run_case(f)["source_status"]["issuer"],"REJECTED")
        f=fixture();f["independent"]["registry"]["entries"][0]["cap_cents"]=79
        self.assertEqual(self.run_case(f)["source_status"]["registry"],"REJECTED")

    def test_bounded_partial_registry(self):
        f=fixture();f["independent"]["registry"]["observations"]=[]
        self.assertEqual(reserve(self.run_case(f)),FAVORABLE)
        f["independent"]["registry"]["entries"][0]["cap_cents"]=110
        self.assertEqual(reserve(self.run_case(f)),INSUFFICIENT)
        f["independent"]["registry"]["entries"][0]["cap_cents"]=79
        self.assertEqual(self.run_case(f)["disputes"]["ISSUER_EXCEEDS_CONTRACT_CAP"],1)

    def test_direction_specific_open_population(self):
        f=fixture(79,80);f["independent"]["registry"]["declares_complete_population"]=False
        self.assertEqual(reserve(self.run_case(f)),ADVERSE)
        f=fixture();f["independent"]["registry"]["declares_complete_population"]=False
        self.assertEqual(reserve(self.run_case(f)),INSUFFICIENT)
        f=fixture();f["independent"]["custody"]["declares_complete_population"]=False
        self.assertEqual(reserve(self.run_case(f)),FAVORABLE)
        f=fixture(79,80);f["independent"]["custody"]["declares_complete_population"]=False
        self.assertEqual(reserve(self.run_case(f)),INSUFFICIENT)

    def test_conflict_detected_even_when_other_source_missing(self):
        f=fixture();f["independent"]["custody"]["assets"][0]["encumbered_cents"]=10
        s,p=sign_public(f,self.keys);s["registry"]=None
        r=evaluate(s,p)
        self.assertEqual(r["disputes"]["ASSET_FIELDS_CONFLICT"],1)
        self.assertEqual(reserve(r),INSUFFICIENT)

    def test_collusion_indistinguishable(self):
        f=fixture(100,80)
        result=self.run_case(f)
        # Hidden 30 cents, not disclosed by either source; same input, opposite truth.
        self.assertEqual(reserve(result),FAVORABLE)
        self.assertLess(100,80+30)

    def test_receipt_replay_and_wrong_signer(self):
        s,p=sign_public(fixture(),self.keys)
        r,d=issue_receipt(s,p,self.keys["verifier"])
        self.assertEqual(replay_receipt(r,s,p),d)
        self.assertEqual(issue_receipt(s,p,self.keys["verifier"])[0],r)
        self.assertNotIn("arithmetic",r["body"])
        r["body"]["escalate"]=True
        with self.assertRaises(ValueError):verify_receipt(r,p)
        with self.assertRaises(ValueError):issue_receipt(s,p,self.keys["issuer"])

    def test_signed_false_receipt_requires_recomputation(self):
        s,p=sign_public(fixture(),self.keys)
        r,_=issue_receipt(s,p,self.keys["verifier"])
        r["body"]["detail_commitment"]="0"*64
        forged=sign("receipt",r["body"],self.keys["verifier"])
        verify_receipt(forged,p) # authentic, not mathematically validated
        with self.assertRaises(ValueError):replay_receipt(forged,s,p)

    def test_witness_challenge_and_supersede(self):
        s,p=sign_public(fixture(),self.keys);r,_=issue_receipt(s,p,self.keys["verifier"])
        s2,p2=sign_public(fixture(79,80),self.keys);self.assertEqual(p,p2)
        r2,_=issue_receipt(s2,p,self.keys["verifier"])
        w=self.keys["witness"]
        events=append_event([],p,w,"PUBLISH",receipt=r)
        cp=checkpoint(events,p)
        with self.assertRaises(ValueError):append_event(events,p,w,"PUBLISH",receipt=r2)
        review=review_request("CHALLENGE",digest(r),None,"SOURCE_DISPUTE",p,self.keys["reviewer"])
        events=append_event(events,p,w,"CHALLENGE",review=review)
        self.assertEqual(verify_log(events,p,cp)["effective_status"],"SUSPENDED_REVIEW")
        correction=review_request("SUPERSEDE",digest(r),digest(r2),"CORRECTED_EVIDENCE",p,self.keys["reviewer"])
        events=append_event(events,p,w,"SUPERSEDE",receipt=r2,review=correction)
        state=verify_log(events,p,cp);self.assertEqual(state["history"][digest(r)],"SUPERSEDED")
        self.assertEqual(state["active"],digest(r2))
        self.assertEqual(len(events),3)
        with self.assertRaises(ValueError):append_event(events,p,w,"CHALLENGE",review=review)

    def test_witness_rollback_split_view_and_unauthorized_review(self):
        s,p=sign_public(fixture(),self.keys);r,_=issue_receipt(s,p,self.keys["verifier"])
        w=self.keys["witness"]
        e=append_event([],p,w,"PUBLISH",receipt=r);cp=checkpoint(e,p)
        with self.assertRaises(ValueError):verify_log([],p,cp)
        s2,_=sign_public(fixture(101,80),self.keys);r2,_=issue_receipt(s2,p,self.keys["verifier"])
        split=append_event([],p,w,"PUBLISH",receipt=r2)
        verify_log(split,p)
        with self.assertRaises(ValueError):verify_log(split,p,cp)
        bad=review_request("CHALLENGE",digest(r),None,"SOURCE_DISPUTE",p,self.keys["issuer"])
        with self.assertRaises(ValueError):append_event(e,p,w,"CHALLENGE",review=bad)
        e[0]["body"]["prev"]="f"*64
        with self.assertRaises(ValueError):verify_log(e,p)

    def test_witness_cannot_supersede_without_challenge_or_same_evidence(self):
        s,p=sign_public(fixture(),self.keys);r,_=issue_receipt(s,p,self.keys["verifier"])
        w=self.keys["witness"]
        events=append_event([],p,w,"PUBLISH",receipt=r)
        req=review_request("SUPERSEDE",digest(r),digest(r),"CORRECTED_EVIDENCE",p,self.keys["reviewer"])
        with self.assertRaises(ValueError):append_event(events,p,w,"SUPERSEDE",receipt=r,review=req)
        ch=review_request("CHALLENGE",digest(r),None,"SOURCE_DISPUTE",p,self.keys["reviewer"])
        events=append_event(events,p,w,"CHALLENGE",review=ch)
        with self.assertRaises(ValueError):append_event(events,p,w,"SUPERSEDE",receipt=r,review=req)

    def test_small_development_qa(self):
        r=from_generator(4)
        self.assertEqual(r["receipts_verified_and_replayed"],48)
        self.assertEqual(r["gated"]["missing"]["reserve_coverage"]["INSUFFICIENT"],16)


if __name__=="__main__":unittest.main()
