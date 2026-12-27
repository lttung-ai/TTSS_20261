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
            p=self.root/(name+".log")
            content = f"T208_TESTED_COMMIT={self.sha}\n== KẾT QUẢ: PASS=217 FAIL=0\nT208_CLI_EXIT=0\n"
            if name == "tsan":
                content += "Archer detected OpenMP application with TSan\n"
            p.write_text(content)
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

    def test_valid_digest_does_not_hide_wrong_sha_or_failure(self):
        path = self.root / "release.log"
        for sha, fail in (("c" * 40, 0), (self.sha, 1)):
            with self.subTest(sha=sha, fail=fail):
                path.write_text(f"TESTED_COMMIT={sha}\n== KẾT QUẢ: PASS=217 FAIL={fail}\n")
                self.evidence["logs"]["release"]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
                with self.assertRaisesRegex(RuntimeError, "Log content"):
                    d.check_acceptance(self.tags, self.evidence, self.root)

    def test_params_stops_on_empty_official_matrix(self):
        import official_report_day3 as report

        d.c.save(self.root / "official.json", {"status": "PASS", "runs": []})
        with patch.object(d, "accepted_source", return_value=self.root), patch.object(d, "E", self.root), \
                patch.object(d.c, "capture", return_value=self.sha), \
                patch.object(d, "measurement_runtime", return_value={}), \
                patch.object(d, "measure") as measure:
            self.assertEqual(len(report.experiment_specs(d.ROOT)[0]), 12)
            with self.assertRaisesRegex(RuntimeError, "thiếu hoặc trùng"):
                d.params()
            measure.assert_not_called()

    def test_checkpoint_refuses_openmp_change(self):
        data = self.root / "random.bin"
        data.write_bytes(b"sample")
        digest = d.c.sha256(data)
        dest = self.root / "checkpoint"
        with patch.object(d, "ROOT", self.root), patch.object(d.c, "EVIDENCE", self.root), \
                patch.object(d.c, "capture", side_effect=[self.sha, ""]), \
                patch.object(d.c, "START_AFFINITY", [0, 1]):
            d.c.save(self.root / "data_manifest.json", {"files": [{"path": "random.bin", "sha256": digest}]})
            (self.root / "build").mkdir()
            (self.root / "build/huffman").write_bytes(b"fixture binary")
            with patch.dict(d.os.environ, {"OMP_PROC_BIND": "close"}):
                runtime = d.measurement_runtime(self.root)
            d.c.save(dest / "validation.json", {"identity": {"kind": "OFFICIAL_V1_0", "source_sha": self.sha,
                     "input_sha256": digest, "threads": [1, 2], "chunk": 65536, "schedule": "static",
                     "reps": 5, "required_tag": "v1.0", "runtime": runtime}})
            with patch.dict(d.os.environ, {"OMP_PROC_BIND": "spread"}), patch.object(d.c, "run") as run:
                with self.assertRaisesRegex(RuntimeError, "experiment identity"):
                    d.measure(self.root, data, dest, [1, 2], 65536, "static", "OFFICIAL_V1_0", "v1.0")
                run.assert_not_called()

    def test_official_input_matrix_excludes_small_samples(self):
        data=d.inputs()
        self.assertEqual(len(data),12)
        self.assertEqual(set(data),{f"{kind}_{size}.bin" for kind in ("text","random","skewed","binary")
                                   for size in ("10MiB","100MiB","1GiB")})


if __name__=="__main__":unittest.main()
