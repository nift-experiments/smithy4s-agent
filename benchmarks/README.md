# Benchmarks

Raw results are in `results.json`. Host: single Linode g6-dedicated-4 (4 dedicated vCPU, 8 GiB, Ubuntu 24.04, us-sea) for all campaign experiments. Medians include sample counts and ranges; raw samples are preserved. Cold/warm/edit definitions and pipeline stage attribution are described in the report and in the campaign instructions. Expensive upstream pipelines (Newton Sphinx notebooks, Smithy sbt/mdoc, OpenUSD full Doxygen) were measured with limited repetitions and are reported as qualified observations where 5-sample precision was not practical.

Benchmark drivers are copied under `verification/` or retained in the campaign workspace `disney-campaign/scripts/`.
