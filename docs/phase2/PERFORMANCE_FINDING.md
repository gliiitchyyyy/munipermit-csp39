# PERF-01 — Public register database N+1 bottleneck

**Observed:** GitHub Actions read-only load with 200 virtual users generated 1,208 requests and 0 errors. Aggregated p95 **7,600 ms**, failing the 2,000 ms target. Public register p95 was 7,600 ms while static frontend home p95 was approximately 540 ms.

**Cause identified:** DRF's permit register serializer fetched `application.address` and `application.zone` for every permit record. The queryset did not eager-load the related Application, creating one SQL query per row.

**Fix:** Apply `Permit.objects.select_related("application")` and add `test_public_register_has_constant_query_count` to assert the public endpoint takes one SQL query even when seven permits are returned.

**Verified retest:** [GitHub Actions extended QA run 51393497570](https://github.com/gliiitchyyyy/munipermit-csp39/actions/runs/51393497570). 200 virtual users, 4,243 requests, 0 failures, aggregate p95 **250 ms**. The measured p95 decreased approximately **96.7%** relative to the 7,600 ms baseline, for this read-only workload and ephemeral runner.

**Scope limitation:** This does not demonstrate a mixed workload of 200 simultaneous file uploads, login requests and state transitions, nor future municipal production hardware behavior.
