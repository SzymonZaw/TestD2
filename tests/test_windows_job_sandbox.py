"""Windows-specific integration checks for browser worker Job Object limits."""
import os
import subprocess
import sys
import time
import unittest

from windows_job_sandbox import attach_worker_job


@unittest.skipUnless(os.name == "nt", "Windows Job Objects require Windows")
class WindowsJobObjectTests(unittest.TestCase):
    def test_job_close_terminates_worker_process(self):
        worker = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(60)"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        job = None
        try:
            job = attach_worker_job(worker)
            self.assertIsNotNone(job)
            job.close()  # KILL_ON_JOB_CLOSE must terminate assigned process.
            job = None
            try:
                worker.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.fail("closing the Job Object did not terminate its worker")
            self.assertIsNotNone(worker.returncode)
        finally:
            if job is not None:
                job.close()
            if worker.poll() is None:
                worker.kill()
                worker.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
