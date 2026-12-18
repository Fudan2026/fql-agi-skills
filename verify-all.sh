#!/bin/bash
# 复麒麟AGI · Skill 组合总核验：一条命令跑全部验证夹具，输出总表
# 用法: bash skills/verify-all.sh
cd "$(dirname "$0")"
PASS=0; FAIL=0
check() { # name, expected_exit, command...
  local name="$1" want="$2"; shift 2
  out=$("$@" 2>&1); got=$?
  if [ "$got" == "$want" ]; then
    echo "✓ $name (exit=$got)"; PASS=$((PASS+1))
  else
    echo "✗ $name (期望 exit=$want, 实际 $got)"; echo "    $out" | head -3; FAIL=$((FAIL+1))
  fi
}

echo "== 旗舰 =="
check "evidence-loop 台账校验" 0 python3 neuroai-evidence-loop/scripts/ledger_check.py assertion neuroai-evidence-loop/validation/valid_assertion_demo.csv
check "evidence-loop 张力校验" 0 python3 neuroai-evidence-loop/scripts/ledger_check.py tension neuroai-evidence-loop/validation/valid_tension_demo.csv

echo "== 脚本类 sb-* =="
check "seed-repro 确定性" 0 python3 sb-seed-repro/scripts/repro_check.py --cmd "echo deterministic"
check "seed-repro 检出不可复现" 1 python3 sb-seed-repro/scripts/repro_check.py --cmd "python3 -c \"import random;print(random.random())\""
check "stats-digest 聚合" 0 python3 sb-stats-digest/scripts/stats_digest.py sb-stats-digest/validation/run1.csv sb-stats-digest/validation/run2.csv
check "citation-check 连续" 0 python3 scripts/citation_check.py validation/citation-check/ok.md
check "citation-check 跳号" 1 python3 scripts/citation_check.py validation/citation-check/bad.md
check "doi-verify 混合" 0 python3 scripts/doi_check.py validation/doi-verify/mixed.md --registry validation/doi-verify/registry.csv
check "confound-check 齐备" 0 python3 scripts/confound_check.py validation/confound-check/full.md
check "confound-check 缺项" 1 python3 scripts/confound_check.py validation/empty.md
check "numbers-extract 孤数" 0 python3 scripts/numbers_extract.py validation/numbers-extract/mixed.md
check "locator-check 真实台账" 1 python3 scripts/locator_check.py ../research/ledger/assertions.md
check "locator-check 构造违规" 1 python3 scripts/locator_check.py validation/ledger_bad.md
check "matrix-readout 真实网格" 0 python3 scripts/matrix_readout.py "$HOME/Science bot/R57_边界_逐种子.csv" --factors "br,le" --metric F
check "taint-split 污染分离" 0 python3 scripts/taint_split.py --results validation/taint-split/results.csv --scan validation/taint-split/scan.csv --keys "br,le,seed" --out validation/taint-split/clean_stats.csv
check "run-replay 一致" 0 python3 scripts/run_replay.py --cmd "cat validation/run-replay/artifact.txt" --file validation/run-replay/artifact.txt --sha "$(sha256sum validation/run-replay/artifact.txt | cut -d' ' -f1)"
check "redline-check 红线" 1 python3 scripts/redline_check.py validation/redline-check/bad.md
check "redline-check 干净" 0 python3 scripts/redline_check.py validation/redline-check/clean.md

echo "== 指令类 sb-*（存在性与体量）==="
for f in sb-round-audit sb-figure-map sb-grid-readout sb-ledger-append sb-prereg-freeze sb-probe-controls sb-verdict-recompute sb-mechanism-map sb-todo-split sb-abstract-split sb-session-digest sb-change-request sb-night-report sb-numbers-extract sb-redline-check sb-session-bootstrap sb-taint-split sb-run-replay; do
  n=$(wc -l < "$f.md" 2>/dev/null || echo MISSING)
  if [ "$n" != "MISSING" ] && [ "$n" -le 120 ]; then
    echo "✓ $f (${n} 行)"; PASS=$((PASS+1))
  else
    echo "✗ $f (行数=$n 超 120 或缺失)"; FAIL=$((FAIL+1))
  fi
done

echo
echo "== 总计: PASS=$PASS FAIL=$FAIL =="
[ "$FAIL" -eq 0 ] && echo "组合核验全部通过" || echo "存在失败项，见上"
exit $FAIL
