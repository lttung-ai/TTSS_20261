"""Final handoff must identify reviewed code and exact-SHA logs before measurement."""
import copy
import hashlib
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"scripts/tv3"))
import day3 as d


class ReleaseGate(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.sha="a"*40
        self.tags={"refs/tags/v1.0":"b"*40,"refs/tags/v1.0^{}":self.sha}
        self.evidence={"source_sha":self.sha,"reviewed_sha":self.sha,"code_identical_to_reviewed":True,
            "review":{"state":"APPROVED","commit_id":self.sha,"html_url":"https://github.com/example/review"},
            "h09_url":"https://github.com/example/handoff","logs":{}}
        # Synthetic fixtures, never experiment output or committed results.
        for name in ("release","asan","tsan"):
            p=self.root/(name+".log");p.write_text("unit-test fixture\n")
            self.evidence["logs"][name]={"path":p.name,"status":"PASS","tested_sha":self.sha,
                "sha256":hashlib.sha256(p.read_bytes()).hexdigest()}

    def test_valid_metadata_and_checksums(self):
        self.assertEqual(d.check_acceptance(self.tags,self.evidence,self.root),self.sha)

    def test_no_release_tag_rejected(self):
        with self.assertRaisesRegex(RuntimeError,"BLOCKED_NO_V1_0"):d.check_acceptance({},self.evidence,self.root)

    def test_moved_release_sha_rejected(self):
        self.tags["refs/tags/v1.0^{}"]="c"*40
        with self.assertRaisesRegex(RuntimeError,"SHA"):d.check_acceptance(self.tags,self.evidence,self.root)

    def test_nonapproved_review_rejected(self):
        for state in ("COMMENTED","CHANGES_REQUESTED","DISMISSED"):
            with self.subTest(state=state):
                data=copy.deepcopy(self.evidence);data["review"]["state"]=state
                with self.assertRaisesRegex(RuntimeError,"approval"):d.check_acceptance(self.tags,data,self.root)

    def test_review_on_different_code_rejected(self):
        self.evidence["review"]["commit_id"]="c"*40
        with self.assertRaisesRegex(RuntimeError,"approval"):d.check_acceptance(self.tags,self.evidence,self.root)

    def test_missing_handoff_or_code_comparison_rejected(self):
        for field in ("h09_url","code_identical_to_reviewed"):
            with self.subTest(field=field):
                data=copy.deepcopy(self.evidence);data[field]=None
                with self.assertRaises(RuntimeError):d.check_acceptance(self.tags,data,self.root)

    def test_missing_final_sanitizer_rejected(self):
        del self.evidence["logs"]["tsan"]
        with self.assertRaisesRegex(RuntimeError,"Release/ASan/TSan"):d.check_acceptance(self.tags,self.evidence,self.root)

    def test_h09_release_merge_requires_maintainer_and_exact_tag(self):
        url = "https://github.com/example/pull/104"
        self.evidence.update(pr_number=104, review={"state": "RELEASE_MERGED", "commit_id": self.sha, "html_url": url})
        pr = {"merged": True, "user": {"login": "lttung-ai"}, "merged_by": {"login": "lttung-ai"},
              "base": {"ref": "main"}, "merge_commit_sha": self.sha, "html_url": url}
        handoff = "TV1 đã review và chốt commit phát hành với CanonDecoder"
        self.assertEqual(d.check_acceptance(self.tags, self.evidence, self.root), self.sha)
        with patch.object(d, "api", return_value=pr), patch.object(d.c, "capture", return_value=handoff):
            d.verify_tv1_review(self.evidence, self.sha)
            for key, invalid in (("merged_by", {"login": "someone-else"}), ("merge_commit_sha", "c" * 40)):
                with self.subTest(key=key), patch.dict(pr, {key: invalid}):
                    with self.assertRaisesRegex(RuntimeError, "release merge"):
                        d.verify_tv1_review(self.evidence, self.sha)

    def test_previous_commit_logs_rejected(self):
        self.evidence["logs"]["tsan"]["tested_sha"]="c"*40
        with self.assertRaisesRegex(RuntimeError,"exact release SHA"):d.check_acceptance(self.tags,self.evidence,self.root)

    def test_modified_log_rejected(self):
        (self.root/"asan.log").write_text("different fixture\n")
        with self.assertRaisesRegex(RuntimeError,"exact release SHA"):d.check_acceptance(self.tags,self.evidence,self.root)

    def test_official_input_matrix_excludes_small_samples(self):
        data=d.inputs()
        self.assertEqual(len(data),12)
        self.assertEqual(set(data),{f"{kind}_{size}.bin" for kind in ("text","random","skewed","binary")
                                   for size in ("10MiB","100MiB","1GiB")})


if __name__=="__main__":unittest.main()
